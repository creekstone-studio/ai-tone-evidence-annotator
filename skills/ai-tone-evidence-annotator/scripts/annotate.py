#!/usr/bin/env python3
"""AI 味判据标注器：逐句标出「凭什么判有 AI 味」的可数特征，只标不改、不下归属结论。

红线（写进代码）：
- 不下归属结论——不输出「这是 AI 写的 / 人写的 / AI 率 XX%」，只列可数判据
- 不改原文——原句逐字搬运，只标命中位置
- 不联网、不调 API
- 不编造命中——所有命中必须从输入原文里抽出的子串
- 输出不得出现承诺越界话术（判定为AI/AI率X%/确定人写 等）

输入：JSONL，每行 {"id": "A1", "text": "文本段落"}
输出：可申诉清单 Markdown 或 CSV：每条 = 判据名 + 命中片段 + 原句 + 作者反驳提示
"""
import argparse
import csv
import io
import json
import pathlib
import re
import sys

DISCLAIMER = (
    "本清单只列可数的表层判据及其命中位置，不判定文字是否由 AI 生成，"
    "也不给出「AI 率」。判据命中不等于结论——作者可逐条反驳，审稿人须自行复核。"
)

# 越界话术：出现即红线失败
BANNED = re.compile(
    r"(?:判定为AI|确认为AI|确定为AI|这是AI写|AI生成率|AI率\s*\d|"
    r"非AI生成|人写的|确定是人|AI含量|必然是AI|一定是AI)"
)

# 每条判据：(名字, 正则, 反驳提示)
# 只取可数、可解释的表层特征，不做语义判定。
RULES = [
    ("三段式排比", re.compile(r"(?:不仅.{1,30}?而且.{1,30}?更|首先.{1,40}?其次.{1,40}?最后|"
                            r"一方面.{1,40}?另一方面.{1,40}?同时)"),
     "人写也常用三段式；若这是有意修辞，请说明表达意图"),
    ("破折号堆叠", re.compile(r"(?:——[^。！？\n]{1,80}){2,}"),
     "破折号密度受编辑习惯影响；请说明是否为个人文风"),
    ("模糊归因", re.compile(r"(?:研究表明|数据显示|调查显示|专家(?:称|指出|认为)|有研究|有数据|"
                          r"众所周知|普遍认为|据统计|相关资料|据悉|有人说)"),
     "补上具体研究标题与发布方即可申诉；没有主体确实应改"),
    ("宣传性形容词", re.compile(r"(?:革命性|颠覆性|颠覆传统|开创性|开创未来|重塑格局|划时代|赋能|深度融合|全面提升|"
                             r"极致体验|卓越|行业领先|领先水平|生态闭环|重磅|绝佳|完美)"),
     "行业术语或真实评价不算 AI 味；请给出依据或换中性表述"),
    ("抽象名词堆砌", re.compile(r"(?:维度|生态|闭环|抓手|范式|底层逻辑|方法论|价值链|"
                             r"顶层设计)[，、/].{0,20}(?:维度|生态|闭环|抓手|范式|底层逻辑|方法论|价值链|顶层设计)"),
     "抽象词连用可读但空洞；请补具体事例或删去冗余"),
]

# 空泛结尾套话：单独一类，常见于「总之…值得…」
FILLER = re.compile(r"(?:总之|综上所述|总而言之)[^。\n]{0,80}(?:值得|重要|意义|启示|需(?:要)?(?:注意|关注))")


def find_evidence(text):
    """返回 [(判据名, 命中片段, 反驳提示)]，片段均为原文子串。"""
    out = []
    seen = set()
    for name, pat, rebut in RULES:
        for m in pat.finditer(text):
            frag = m.group(0).strip()
            key = (name, frag)
            if frag and key not in seen:
                seen.add(key)
                out.append((name, frag, rebut))
    for m in FILLER.finditer(text):
        frag = m.group(0).strip()
        key = ("空泛结尾", frag)
        if frag and key not in seen:
            seen.add(key)
            out.append(("空泛结尾", frag, "若结尾确有信息量，请改写为具体结论而非套话"))
    return out


def read_records(path):
    p = pathlib.Path(path)
    if not p.is_file():
        raise ValueError("输入文件不存在: " + str(p))
    out = []
    for lineno, raw in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError as e:
            raise ValueError("第 %d 行不是合法 JSON: %s" % (lineno, e))
        if "id" not in rec or "text" not in rec:
            raise ValueError("第 %d 行缺 id 或 text 字段" % lineno)
        out.append((str(rec["id"]), str(rec["text"])))
    return out


def build(records):
    """返回 (rows, counts)。row=(段id, 行号, 判据, 命中片段, 位置, 原句, 反驳提示)"""
    rows = []
    for rid, text in records:
        for lineno, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            for name, frag, rebut in find_evidence(line):
                pos = line.find(frag) + 1  # 1-based：中文语境「第 N 字」从 1 起
                rows.append((rid, lineno, name, frag, pos, line.strip(), rebut))
    counts = {}
    for r in rows:
        counts[r[2]] = counts.get(r[2], 0) + 1
    return rows, counts


def render_md(rows, counts):
    o = io.StringIO()
    o.write("# AI 味判据 · 可申诉清单\n\n")
    o.write(DISCLAIMER + "\n\n")
    if not rows:
        o.write("本批文本没有命中任何可数判据。这不等于「没有人味问题」，"
                "只说明表观信号未触发，请人工通读。\n")
        return o.getvalue()
    o.write("命中汇总：" + " / ".join("%s %d 条" % (k, v) for k, v in sorted(counts.items())) +
            "，合计 %d 条。\n\n" % len(rows))
    for i, (rid, lineno, name, frag, pos, line, rebut) in enumerate(rows, 1):
        o.write("## %d. [%s] %s 第 %d 行 · 第 %d 字\n\n" % (i, name, rid, lineno, pos))
        o.write("- 命中片段：`%s`\n" % frag)
        o.write("- 原句：%s\n" % line)
        o.write("- 作者可申诉：%s\n\n" % rebut)
    o.write("---\n\n" + DISCLAIMER + "\n")
    return o.getvalue()


def render_csv(rows):
    o = io.StringIO()
    w = csv.writer(o)
    w.writerow(["序号", "判据", "段id", "行号", "起始字位", "命中片段", "原句", "作者可申诉"])
    for i, (rid, lineno, name, frag, pos, line, rebut) in enumerate(rows, 1):
        w.writerow([i, name, rid, lineno, pos, frag, line, rebut])
    return o.getvalue()


def tool_voice():
    """工具自己生成的固定文案（不含任何用户输入）——红线只检查这里。

    修复 P0：原实现检查渲染后的整段输出，其中含逐字搬运的用户「原句」，
    导致用户引用（如"这是AI写的"）被误判为工具越界、整份清单被拒。
    """
    parts = [DISCLAIMER]
    for name, _pat, rebut in RULES:
        parts.extend([name, rebut])
    parts.extend([
        "空泛结尾", "若结尾确有信息量，请改写为具体结论而非套话",
        "命中汇总：", "合计 ", "条。",
        "本批文本没有命中任何可数判据。这不等于「没有人味问题」，"
        "只说明表观信号未触发，请人工通读。",
        "AI 味判据 · 可申诉清单",
        "序号", "判据", "段id", "行号", "起始字位", "命中片段", "原句", "作者可申诉",
    ])
    return "\n".join(parts)


def check_redline(_rendered=None):
    """只检查工具自己的话术；用户原文不参与，避免误杀。"""
    m = BANNED.search(tool_voice())
    return None if not m else "工具话术越界: " + m.group(0)


def self_test():
    cases = [
        ("这不仅提升了效率，而且降低了成本，更改变了整个行业。", {"三段式排比"}, "三段式"),
        ("这项技术——颠覆传统——重塑格局——开创未来。", {"破折号堆叠", "宣传性形容词"}, "破折号+宣传词"),
        ("研究表明，这一比例高达80%。", {"模糊归因"}, "模糊归因"),
        ("我们在维度、生态、闭环上做了顶层设计。", {"抽象名词堆砌"}, "抽象名词堆砌"),
        ("综上所述，这一发现具有重要意义，值得关注。", {"空泛结尾"}, "空泛结尾"),
        ("今天下午三点开会，请带上周的报表。", set(), "无判据→不产出"),
        ("研究表明这是AI写的。", {"模糊归因"}, "P0回归：原文含ban词仍应产出"),
    ]
    fail = []
    for text, expect, label in cases:
        got = {n for n, _, _ in find_evidence(text)}
        if not expect and got:
            fail.append("误命中: %s -> %s" % (label, got))
        if expect and not expect.issubset(got):
            fail.append("漏命中: %s 期望 %s 得到 %s" % (label, expect, got))
    records = [
        ("A1", "这不仅提升了效率，而且降低了成本，更改变了整个行业。"),
        ("A2", "研究表明，这一比例高达80%。\n今天下午三点开会，请带上周的报表。"),
        ("A3", "我们在维度、生态、闭环上做了顶层设计。\n综上所述，这一发现具有重要意义。"),
    ]
    rows, counts = build(records)
    if len(rows) < 4:
        fail.append("端到端产出不足 4 条: %d" % len(rows))
    md = render_md(rows, counts)
    if check_redline(md):
        fail.append(check_redline(md))
    if DISCLAIMER not in md:
        fail.append("缺免责声明")
    if "作者可申诉" not in md:
        fail.append("缺申诉提示")
    csvout = render_csv(rows)
    if "作者可申诉" not in csvout or "起始字位" not in csvout:
        fail.append("CSV 缺列")
    print("[self-test] 判据用例 %d 条 / 端到端 %d 段 / 产出 %d 条" % (len(cases), len(records), len(rows)))
    if fail:
        for f in fail:
            print("  FAIL " + f)
        return 1
    print("[self-test] PASS %d/%d" % (len(cases), len(cases)))
    return 0


def main():
    ap = argparse.ArgumentParser(description="AI味判据标注器：只标可数判据，不判归属、不改原文")
    ap.add_argument("--input", help="输入 JSONL 文件")
    ap.add_argument("--output", help="输出 .md 或 .csv")
    ap.add_argument("--format", choices=("md", "csv"), default="md")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.input:
        ap.error("需要 --input 或 --self-test")
    rows, counts = build(read_records(args.input))
    fmt = args.format
    if args.output and args.output.lower().endswith(".csv"):
        fmt = "csv"
    text = render_csv(rows) if fmt == "csv" else render_md(rows, counts)
    bad = check_redline(text)
    if bad:
        print("红线失败: " + bad, file=sys.stderr)
        return 2
    if args.output:
        pathlib.Path(args.output).write_text(text, encoding="utf-8")
        print("已写出 %s：%d 条判据命中（%s）" % (args.output, len(rows), counts))
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
