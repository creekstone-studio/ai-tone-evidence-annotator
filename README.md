# AI 味判据标注器 · ai-tone-evidence-annotator

> 只标「凭什么判有 AI 味」的可数判据，不下归属结论、不改原文、不给 AI 率。
> Flags the countable cues behind an "AI-sounding" verdict — never decides authorship, never rewrites, never gives an AI score.

逐句标出可数、可解释的 AI 味表观判据，附命中片段、原句与字位，输出**可申诉清单**。中英文文本都支持。
Annotates countable, explainable surface cues sentence by sentence, with the matched snippet, original line and position — output is an **appealable list**. Works on both Chinese and English text.

**给谁用**：审稿人复核稿件要有据可查；投稿作者被判「AI 味」要能逐条申诉；编辑在去 AI 味前要先看清判据落在哪。三者要的是同一件事——**看见证据，而不是接受判决**。
**Who it's for**: reviewers who need checkable evidence, authors who need to appeal a flag line by line, editors who want to see the cues before rewriting. All three want the same thing — **to see the evidence, not just a verdict**.

## 一眼看懂 · See it work

别的工具先判你「有 AI 味」再帮你改；这里反过来——**不替你改，只把「凭什么判」摊成一张能逐条反驳的清单**。裁决权在你，不在工具。
Other tools flag you "AI-ish" then rewrite it. This one reverses the order — **it never rewrites; it lays out the evidence so you can appeal every line**. The verdict is yours, not the tool's.

输入 / Input：
```jsonl
{"id": "A1", "text": "研究表明，这一革命性方案赋能行业生态，实现了跨越式发展。综上所述，具有重要意义。"}
```

真实输出 / Real output（脚本实跑，逐字节选；原文件首尾的免责声明在此省略）：

```
命中汇总：宣传性形容词 2 条 / 模糊归因 1 条 / 空泛结尾 1 条，合计 4 条。

## 1. [模糊归因] A1 第 1 行 · 第 1 字

- 命中片段：`研究表明`
- 原句：研究表明，这一革命性方案赋能行业生态，实现了跨越式发展。综上所述，具有重要意义。
- 作者可申诉：补上具体研究标题与发布方即可申诉；没有主体确实应改

## 2. [宣传性形容词] A1 第 1 行 · 第 8 字

- 命中片段：`革命性`
- 原句：研究表明，这一革命性方案赋能行业生态，实现了跨越式发展。综上所述，具有重要意义。
- 作者可申诉：行业术语或真实评价不算 AI 味；请给出依据或换中性表述

## 3. [宣传性形容词] A1 第 1 行 · 第 13 字

- 命中片段：`赋能`
- 原句：研究表明，这一革命性方案赋能行业生态，实现了跨越式发展。综上所述，具有重要意义。
- 作者可申诉：行业术语或真实评价不算 AI 味；请给出依据或换中性表述

## 4. [空泛结尾] A1 第 1 行 · 第 29 字

- 命中片段：`综上所述，具有重要意义`
- 原句：研究表明，这一革命性方案赋能行业生态，实现了跨越式发展。综上所述，具有重要意义。
- 作者可申诉：若结尾确有信息量，请改写为具体结论而非套话
```

> 判据是可讨论的证据，不是判决书。命中不等于结论——这就是为什么这份清单值得收藏，也是为什么值得你开 issue 挑错。
> A cue is discussable evidence, not a verdict. A hit is not a conclusion — that's why this list is worth bookmarking, and why it's worth opening an issue when it's wrong.

## 为什么 · Why

投稿人被告知「有 AI 味」却不知哪句触发，审稿人只有结论无法复核；市面上的去 AI 味工具都在「帮你改」，没人告诉你「凭什么判」。本工具补这个反向位：把判据摊开，让人自己申诉。
Authors are told "this sounds AI-generated" without knowing which sentence triggered it; reviewers have a verdict but no way to check it. Every de-AI tool rewrites — none shows the evidence. This tool fills that gap: it lays out the cues so a human can appeal.

## 判据 · Cues

| 判据 Cue | 中文触发 ZH | 英文触发 EN |
|---|---|---|
| 三段式排比 Three-part parallelism | 不仅…而且…更 | ❌ 不启用（英文此结构属正常修辞 / normal in EN prose） |
| 破折号堆叠 Dashed inserts | —— —— —— | ❌ 不启用（英文破折号是标配 / standard punctuation in EN） |
| 模糊归因 Vague attribution | 研究表明 / 数据显示 / 专家称 | research shows / studies suggest / experts say / it is widely believed |
| 宣传性形容词 Promotional adjectives | 革命性 / 赋能 / 行业领先 | groundbreaking / cutting-edge / game-changing / revolutionary |
| 抽象名词堆砌 Abstract-noun stacking | 维度、生态、闭环连用 | ⚠️ 需行业白名单，默认关闭 / gated behind a domain whitelist, off by default |
| 空泛结尾 Filler ending | 综上所述…重要意义 | in conclusion… important / worth noting |
| 翻译腔套话 Translationese | 基于…背景下，通过…方式 | By leveraging X, we seamlessly achieve Y / delve into / testament to |

> 英文只启用**低误判**判据：架构成语（framework / ecosystem）在英文技术写作里是正经术语，乱标会砸掉「可申诉」的招牌。
> English enables only **low-false-positive** cues: terms like framework/ecosystem are legitimate in EN technical writing — over-flagging would break the "appealable" promise.

## 复验模式 · Verify mode

去 AI 味之后，回答下一问：「这次改动作真去味了吗，有没有误删真数据？」对清理前后两份文本做集合级比对，不做逐句对齐。
After a de-AI pass, answers the next question: "did it actually work, and did it delete any real data?" Compares before/after text at the set level — no sentence-level alignment.

```bash
python3 scripts/annotate.py --verify --before before.jsonl --after after.jsonl --output verify.md
```

报告四项 / The report has four parts:
1. 判据命中变化 cue count before → after
2. 消失的判据（去味效果）cues that disappeared (de-AI effect)
3. 新增的判据（换皮信号：旧套话换成另一种 AI 腔）new cues (cosmetic swap signal)
4. 保护角标存活（误删红线：ISO 9001 / n=312 / p<0.01 / SEC 10-K 等）protected-footnote survival (false-deletion red line)

保护角标被删 → 标出请人复核，**不以判据下降为准判成功**。报告只列证据，不下「去味成功/失败」判决。
Deleted footnotes → flagged for human review; **a drop in cue count alone never counts as success**. The report lists evidence, never rules "success/failure".

## 用法 · Usage

文本整理成 JSONL，每行一段 / Prepare JSONL, one segment per line:
```jsonl
{"id": "A1", "text": "研究表明，这一比例高达80%。"}
{"id": "A2", "text": "Research shows this ratio reaches 80%."}
```

标注 / Annotate:
```bash
python3 scripts/annotate.py --input draft.jsonl --output cues.md --format md
# --format csv 输出可归档表格 / archived table output
# --lang en 全英文输出（报告/CSV/复验/提示），默认 zh / full English output; default zh
```

复验 / Verify:
```bash
python3 scripts/annotate.py --verify --before before.jsonl --after after.jsonl --output verify.md --lang en
```

纯英文用户：加 `--lang en`，报告、表头、命令行提示全部英文，无需任何中文知识。
English-only users: add `--lang en` — report, CSV headers and CLI messages are all in English, no Chinese needed.

自检 / Self-test:
```bash
python3 scripts/annotate.py --self-test
# 7 条判据用例 + 3 段端到端 + 1 组复验 + 红线静态检查
# 7 cue cases + 3 end-to-end + 1 verify group + red-line static check
```

## 红线 · Red lines

1. 不判归属（不输出「这是 AI 写的 / AI 率 XX%」）/ No authorship verdict ("AI-written" / "AI score XX%").
2. 不改原文——逐字搬运，只标位置 / No rewriting — verbatim original, positions only.
3. 不联网、不调 API / No network, no API calls.
4. 不编造命中——片段必须是原文子串 / No fabricated hits — snippets must be substrings of the input.
5. 不越界承诺——脚本静态拦截 / No overreaching claims — statically blocked by the script.

## 安装 · Install

```bash
npx skills add creekstone-studio/ai-tone-evidence-annotator
```

## 反馈 · Feedback

判据判错了、漏判了，或误报了人写的内容？开一个 issue，判据会随真实反馈迭代。判据误报与漏报同样重要——这份清单的价值在于可申诉，你的反例就是下一次修正的依据。
A cue is wrong, missed, or flags human writing by mistake? Open an issue — cues evolve with real feedback. False positives matter as much as misses: this list is valuable because it is appealable, and your counterexample is the next fix.

开 issue 时附上三样，判据就能定位：**原句**（逐字）、**命中的判据名**、**你期望的结果**（该判 / 不该判，为什么）。复验模式的问题请加 `[verify]` 前缀。
To make a cue fixable, include three things in the issue: **the original line** (verbatim), **the cue name that fired**, and **what you expected** (flagged or not, and why). Prefix verify-mode issues with `[verify]`.

→ 提 issue / Open an issue: https://github.com/creekstone-studio/ai-tone-evidence-annotator/issues

## 许可 · License

MIT
