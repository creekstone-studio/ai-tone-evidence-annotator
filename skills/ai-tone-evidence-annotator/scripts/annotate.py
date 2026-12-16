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
    "也不给出「AI 率」。判据命中不等于结论——作者可逐条反驳，审稿人须自行复核。\n"
    "This list shows only countable surface cues and their positions. It never decides "
    "authorship and gives no AI probability. A cue hit is not a verdict — the author may "
    "appeal each item, and the reviewer must verify independently."
)

# 越界话术：出现即红线失败（中文断言式 + 英文断言式）。
# 英文版只拦「断言式」话术；免责声明里的否定式表述（gives no AI probability）不命中。
BANNED = re.compile(
    r"(?:判定为AI|确认为AI|确定为AI|这是AI写|AI生成率|AI率\s*\d|"
    r"非AI生成|人写的|确定是人|AI含量|必然是AI|一定是AI|"
    r"this (?:text|draft|content) is (?:ai|artificially)[- ]?(?:generated|written)|"
    r"ai probability (?:is|of|score)|definitely (?:ai|human)-?(?:written|generated)|"
    r"authored by ai|ai[- ]generated with \d+\s*% confidence)",
    re.IGNORECASE,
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

# 英文判据：只启用低误判的四类。名字带 [EN] 后缀，与中文判据区分。
# 刻意不启用：三段式（英文正常修辞）、破折号（标配标点）、抽象名词堆砌（framework/ecosystem 是正经术语）。
# 来源：ai-clean-master 底线词表（MIT），只取判据不取清理执行。
RULES_EN = [
    ("模糊归因 [EN]", re.compile(
        r"(?:research (?:shows|indicates|suggests)|studies (?:show|indicate|suggest)|"
        r"experts (?:say|claim|believe)|it is widely (?:believed|known|accepted)|"
        r"according to (?:research|studies|experts)|data (?:shows|suggests))", re.IGNORECASE),
     "Supply the specific study and publisher to appeal; without a subject it should be revised."),
    ("宣传性形容词 [EN]", re.compile(
        r"(?:groundbreaking|cutting-edge|game-changing|revolutionary|paradigm[- ]shift|"
        r"best-in-class|world-class|unprecedented|transformative|state-of-the-art)", re.IGNORECASE),
     "A real evaluation or industry term is not a cue; give evidence or use neutral wording."),
    ("翻译腔套话 [EN]", re.compile(
        r"(?:by leveraging [^.]{1,80}?(?:seamlessly|effectively|successfully)|"
        r"delve into|testament to|rich tapestry|unlock the full potential|"
        r"in today'?s (?:fast-paced|digital|ever-evolving))", re.IGNORECASE),
     "Rewrite as a plain cause-and-effect sentence; these are stock LLM phrases."),
]
FILLER_EN = re.compile(
    r"(?:in conclusion|to summarize|in summary|overall)[^.\n]{0,120}"
    r"(?:important|significant|worth noting|valuable|key takeaway)", re.IGNORECASE)

# 保护边界：可数的真实角标特征。命中＝真实信息，标注/清理时不得当作 AI 味处理。
# 来源：ai-clean-master 行业角标保护规则（MIT），只取判据不取清理执行。
# 只收「表形可数」的标准号/统计量，不做语义判断。
PROTECTED = re.compile(
    r"(?:"
    r"\bISO\s?\d{4,5}(?:[-\s]\d+)*(?:[\s/][A-Z]\d+)?"
    r"|\bGB/T\s?\d+(?:-\d+)?"
    r"|\bIEC\s?\d{4,5}(?:-\d+)?"
    r"|\bASTM\s?[A-Z]\d+"
    r"|\bn\s*=\s*\d+"
    r"|\bp\s*[<≤]\s*0?\.\d+"
    r"|\b\d{2,3}%\s*CI\s*\[[^\]]+\]"
    r"|\bFDA\s?\d{3}\(k\)"
    r"|国械注准\s*\d+"
    r"|Non-GAAP"
    r"|SEC\s?Form\s?10-K"
    r"|\bEBITDA\b"
    r"|Source:\s*(?:Wind|Bloomberg|彭博)"
    r"|过往业绩不代表未来收益"
    r"|\bScope\s*[123]\b"
    r"|\bISO\s?14064\b"
    r"|\btCO2e\b"
    r"|\bLCOE\b"
    r"|\b(?:IEEE|ACM|arXiv)\b"
    r"|基金项目(?:编号)?\s*[:：]?\s*\d+"
    r")",
    re.IGNORECASE,
)

VERIFY_DISCLAIMER = (
    "本报告只呈现清理前后的表层判据计数变化与保护角标存活情况，"
    "不判定去味是否成功，也不判定文字作者。是否接受清理结果，由人复核决定。"
)


def find_protected(text):
    """返回保护角标片段集合（原文子串）；命中即真实信息，不得当 AI 味处理。"""
    return {m.group(0).strip() for m in PROTECTED.finditer(text) if m.group(0).strip()}


def find_evidence(text):
    """返回 [(判据名, 命中片段, 反驳提示)]，片段均为原文子串。"""
    out = []
    seen = set()
    # 中文判据 + 英文判据两套都跑；名字天然带 [EN] 后缀区分，无需语言检测。
    for name, pat, rebut in RULES + RULES_EN:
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
    for m in FILLER_EN.finditer(text):
        frag = m.group(0).strip()
        key = ("空泛结尾 [EN]", frag)
        if frag and key not in seen:
            seen.add(key)
            out.append(("空泛结尾 [EN]", frag, "Rewrite the ending as a concrete conclusion, not a cliché."))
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


def collect_protected(records):
    """把多条记录里的保护角标汇总成一个集合。"""
    out = set()
    for _rid, text in records:
        out |= find_protected(text)
    return out


def verify(before, after):
    """集合级复验：不做逐句对齐，只做计数与集合比较。

    返回 dict：
      counts_before / counts_after : 判据名 -> 命中条数
      total_before / total_after   : 命中总条数
      disappeared                  : 清理前命中、清理后归零的判据名（消失的 AI 味）
      emerged                      : 清理前无、清理后新出现的判据名（清理引入的新 AI 味）
      prot_before / prot_after     : 保护角标片段集合
      prot_lost                    : 清理前有、清理后消失的保护角标（疑似误删真数据）
    """
    _rows_b, counts_b = build(before)
    _rows_a, counts_a = build(after)
    keys = set(counts_b) | set(counts_a)
    disappeared = sorted(k for k in keys if counts_b.get(k, 0) > 0 and counts_a.get(k, 0) == 0)
    emerged = sorted(k for k in keys if counts_b.get(k, 0) == 0 and counts_a.get(k, 0) > 0)
    prot_b = collect_protected(before)
    prot_a = collect_protected(after)
    return {
        "counts_before": counts_b,
        "counts_after": counts_a,
        "total_before": sum(counts_b.values()),
        "total_after": sum(counts_a.values()),
        "disappeared": disappeared,
        "emerged": emerged,
        "prot_before": prot_b,
        "prot_after": prot_a,
        "prot_lost": sorted(prot_b - prot_a),
    }


def render_verify(v):
    """把复验结果渲染成可申诉风格的报告——列证据，不下通过/不通过判决。"""
    o = io.StringIO()
    o.write("# AI 味复验报告 · 清理前 → 清理后\n\n")
    o.write(VERIFY_DISCLAIMER + "\n\n")

    o.write("## 一、判据命中变化\n\n")
    tb, ta = v["total_before"], v["total_after"]
    delta = ta - tb
    if delta < 0:
        trend = "下降 %d 条" % (-delta)
    elif delta > 0:
        trend = "上升 %d 条" % delta
    else:
        trend = "持平"
    o.write("清理前 %d 条 → 清理后 %d 条（%s）。\n\n" % (tb, ta, trend))

    o.write("| 判据 | 清理前 | 清理后 |\n|---|---:|---:|\n")
    keys = sorted(set(v["counts_before"]) | set(v["counts_after"]))
    for k in keys:
        o.write("| %s | %d | %d |\n" % (
            k, v["counts_before"].get(k, 0), v["counts_after"].get(k, 0)))
    o.write("\n")

    o.write("## 二、消失的判据（去味效果）\n\n")
    if v["disappeared"]:
        o.write("清理后归零：%s。\n\n" % "、".join(v["disappeared"]))
    else:
        o.write("无判据归零——表观 AI 味信号一条都没消失。\n\n")

    o.write("## 三、新增的判据（换皮信号）\n\n")
    if v["emerged"]:
        o.write("清理后新出现：%s。\n" % "、".join(v["emerged"]))
        o.write("注意：旧套话可能被换成了另一种 AI 腔，这不算真去味。请人工看这几类。\n\n")
    else:
        o.write("无新增判据类型。\n\n")

    o.write("## 四、保护角标存活（误删红线）\n\n")
    o.write("清理前 %d 处 → 清理后 %d 处。\n\n" % (
        len(v["prot_before"]), len(v["prot_after"])))
    if v["prot_lost"]:
        o.write("**疑似误删真数据**：%s。\n\n" % "、".join("`%s`" % s for s in v["prot_lost"]))
        o.write("这些是标准号/统计量，不是 AI 味。请人工复核——若确被删除，判去味失败，不以判据下降为准。\n\n")
    else:
        o.write("保护角标全部存活，未发现误删。\n\n")

    o.write("---\n\n")
    o.write("复核提示：本报告为集合级比对，不做逐句对齐；命中数下降不等于内容变好。")
    o.write("是否接受清理结果，须由人通读原文后决定。\n\n")
    o.write(VERIFY_DISCLAIMER + "\n")
    return o.getvalue()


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
    for name, _pat, rebut in RULES + RULES_EN:
        parts.extend([name, rebut])
    parts.extend([
        "空泛结尾", "若结尾确有信息量，请改写为具体结论而非套话",
        "空泛结尾 [EN]", "Rewrite the ending as a concrete conclusion, not a cliché.",
        "命中汇总：", "合计 ", "条。",
        "本批文本没有命中任何可数判据。这不等于「没有人味问题」，"
        "只说明表观信号未触发，请人工通读。",
        "AI 味判据 · 可申诉清单",
        "序号", "判据", "段id", "行号", "起始字位", "命中片段", "原句", "作者可申诉",
        # 复验模式固定话术
        VERIFY_DISCLAIMER,
        "AI 味复验报告 · 清理前 → 清理后",
        "一、判据命中变化", "二、消失的判据（去味效果）",
        "三、新增的判据（换皮信号）", "四、保护角标存活（误删红线）",
        "清理前", "清理后", "判据", "持平", "下降 ", "上升 ",
        "疑似误删真数据", "保护角标全部存活，未发现误删",
        "旧套话可能被换成了另一种 AI 腔，这不算真去味。请人工看这几类。",
        "复核提示：本报告为集合级比对，不做逐句对齐；命中数下降不等于内容变好。",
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
    # 复验模式用例（独立一组，不改变上面 7 条判据用例的计数口径）
    before = [
        ("B1", "研究表明，这一比例高达80%。"),
        ("B2", "我们在维度、生态、闭环上做了顶层设计。"),
        ("B3", "测量遵循 ISO 9001 标准，样本 n=312，p<0.01。"),
    ]
    after = [
        ("A1", "根据 2025 年年度报告，这一比例为80%。"),  # 模糊归因消失
        ("A2", "我们在维度、生态、闭环上做了顶层设计。"),  # 抽象名词堆砌未动
        ("A3", "测量遵循 GB/T 标准，样本 n=312，p<0.01。"),  # ISO 被换成 GB/T：保护角标变了
    ]
    v = verify(before, after)
    if v["total_after"] >= v["total_before"]:
        fail.append("复验：判据总数未下降（用例设计应下降）")
    if "模糊归因" not in v["disappeared"]:
        fail.append("复验：应检出『模糊归因』消失，得到 %s" % v["disappeared"])
    if "ISO 9001" not in v["prot_lost"]:
        fail.append("复验：应检出 ISO 9001 保护角标丢失，得到 %s" % v["prot_lost"])
    if "n=312" in v["prot_lost"] or "p<0.01" in v["prot_lost"]:
        fail.append("复验：存活的统计量被误判为丢失")
    vrep = render_verify(v)
    if check_redline(vrep):
        fail.append("复验报告红线：" + check_redline(vrep))
    if "疑似误删真数据" not in vrep or "复核提示" not in vrep:
        fail.append("复验报告缺误删提示或复核提示")

    # 英文判据用例（独立一组，不改变 7 条中文用例计数口径）
    en_cases = [
        ("Research shows that this ratio reaches 80%.", {"模糊归因 [EN]"}, "EN vague attribution"),
        ("This is a groundbreaking, cutting-edge platform.", {"宣传性形容词 [EN]"}, "EN promo adjectives"),
        ("By leveraging advanced mechanisms, we seamlessly achieve the goal.",
         {"翻译腔套话 [EN]"}, "EN translationese"),
        ("In conclusion, this finding is important for the field.", {"空泛结尾 [EN]"}, "EN filler ending"),
        ("We shipped the build at 3pm and the tests passed.", set(), "EN no cue → no output"),
        # 英文术语不应误命中抽象名词堆砌（该判据只启用于中文）
        ("The framework and ecosystem are well documented.", set(), "EN legit terms not flagged"),
    ]
    en_fail = 0
    for text, expect, label in en_cases:
        got = {n for n, _, _ in find_evidence(text)}
        if expect and not expect.issubset(got):
            fail.append("EN漏命中: %s 期望 %s 得到 %s" % (label, expect, got))
            en_fail += 1
        if not expect and got:
            fail.append("EN误命中: %s -> %s" % (label, got))
            en_fail += 1

    print("[self-test] 判据用例 %d 条 / 端到端 %d 段 / 产出 %d 条 / 复验 1 组 / 英文 %d 条" % (
        len(cases), len(records), len(rows), len(en_cases)))
    if fail:
        for f in fail:
            print("  FAIL " + f)
        return 1
    print("[self-test] PASS %d/%d（+复验 1 组 +英文 %d 条）" % (
        len(cases), len(cases), len(en_cases)))
    return 0


def main():
    ap = argparse.ArgumentParser(description="AI味判据标注器：只标可数判据，不判归属、不改原文")
    ap.add_argument("--input", help="输入 JSONL 文件")
    ap.add_argument("--output", help="输出 .md 或 .csv")
    ap.add_argument("--format", choices=("md", "csv"), default="md")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--verify", action="store_true", help="复验模式：比对清理前后两份 JSONL")
    ap.add_argument("--before", help="复验：清理前 JSONL")
    ap.add_argument("--after", help="复验：清理后 JSONL")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.verify:
        if not args.before or not args.after:
            ap.error("复验模式需要 --before 和 --after 两个 JSONL 文件")
        v = verify(read_records(args.before), read_records(args.after))
        text = render_verify(v)
        bad = check_redline(text)
        if bad:
            print("红线失败: " + bad, file=sys.stderr)
            return 2
        if args.output:
            pathlib.Path(args.output).write_text(text, encoding="utf-8")
            print("已写出 %s：判据 %d→%d，保护角标疑似误删 %d 处" % (
                args.output, v["total_before"], v["total_after"], len(v["prot_lost"])))
        else:
            sys.stdout.write(text)
        return 0
    if not args.input:
        ap.error("需要 --input / --verify 或 --self-test")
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
