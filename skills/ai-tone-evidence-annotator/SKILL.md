---
name: ai-tone-evidence-annotator
version: 1.1.0
display_name: AI味判据标注器
display_name_en: AI Tone Evidence Annotator
description_zh: 逐句标出「凭什么判有 AI 味」的可数判据（三段式、破折号密度、模糊归因、宣传词、抽象名词堆砌、空泛结尾），附原句与命中位置，输出可申诉清单；另可复验去味效果——比对清理前后判据变化、抓换皮与误删真数据。只标不改，不判是否 AI 生成。
description_en: Annotate countable surface cues behind an "AI-sounding" verdict (three-part parallelism, dash density, vague attribution, promotional words, abstract-noun stacking, filler endings) with exact snippets and positions; also verify de-AI-ing by comparing before/after cues, catching cosmetic swaps and deleted real footnotes. Flags evidence, never decides authorship.
description: 对文本逐句给出可数、可解释的 AI 味判据：三段式排比、破折号堆叠、模糊归因、宣传性形容词、抽象名词堆砌、空泛结尾。每条附命中片段、原句、字位与作者可申诉理由，只标不改、不判归属、不给 AI 率。另支持复验模式：比对清理前后两份文本，报告判据增减、换皮信号与保护角标误删。触发场景：AI味检测、文章判据、审稿复核、去AI味前先看清判据、去AI味效果复验、可申诉清单、tone evidence、AI writing cues。Use to show why a text reads AI-ish without labeling who wrote it, and to verify whether a de-AI-ing pass actually worked. Never rewrites, never gives an AI probability.
examples_zh:
- "标出这篇文章里哪些句子被判有 AI 味，附判据和原句"
- "审稿人要复核，给我一份可申诉的 AI 味判据清单"
- "去 AI 味之前，先告诉我凭什么判它有 AI 味"
- "这份稿子改前改后我都给你，复验一下 AI 味是不是真去掉了、有没有误删真数据"
examples_en:
- "Flag which sentences read AI-ish in this draft, with the exact cues"
- "Give me an appealable list of tone cues for a reviewer to check"
- "Before rewriting, show me the evidence behind the AI-tone verdict"
- "Here are the before and after drafts — verify whether the de-AI-ing worked and no real footnotes were lost"
agent_created: true
---

# AI 味判据标注器

## 何时用

投稿作者被告知「这篇有 AI 味」却不知道哪句触发，审稿人只有结论无法复核。市面上去 AI 味的 skill 全是「帮你改」，没有一个是「告诉你凭什么判」。本 skill 补这个反向位：把判据摊开，让人自己申诉。

## 红线（违反即失败）

1. **不判归属**——不输出「这是 AI 写的 / 人写的 / AI 率 XX%」。判据命中只是表层信号，不是作者身份结论。
2. **不改原文**——原句逐字搬运，只标命中片段与字位；不改写、不润色。
3. **不联网、不调 API**。
4. **不编造命中**——所有片段必须是输入原文的子串，字位是真实位置。
5. **不越界承诺**——输出不得出现「判定为 AI / 确定人写 / AI 率」这类话术；脚本静态拦截。

若用户要求「直接判断是不是 AI 写的」「给个 AI 率」「顺手把 AI 味去掉」，拒绝并说明边界：本工具只列判据，裁决与改写都不做。

## 工作流

1. 把文本整理成 JSONL，每行一段：`{"id": "A1", "text": "这不仅提升了效率，而且降低了成本，更改变了行业。"}`。
2. 运行：
   ```bash
   python3 scripts/annotate.py --input draft.jsonl --output cues.md --format md
   # --format csv 输出可归档表
   ```
3. 每条判据给：判据名、命中片段、原句、起始字位、作者可申诉理由。
4. 作者逐条反驳、审稿人逐条复核——这一步由人做，工具不代替。

### 复验模式（去味效果对照）

用户拿「清理前 / 清理后」两份文本来问「AI 味是不是真去掉了」时用。仍不改原文、不下判决，只列变化证据。

1. 两份文本各整理成 JSONL（`before.jsonl` / `after.jsonl`），`id` 不必对应——本模式是集合级比对，不做逐句对齐。
2. 运行：
   ```bash
   python3 scripts/annotate.py --verify --before before.jsonl --after after.jsonl --output verify.md
   ```
3. 报告给四项：判据命中变化（前→后）、消失的判据（去味效果）、新增的判据（换皮信号）、保护角标存活（误删红线）。
4. 保护角标 = 真实标准号/统计量（ISO 9001、GB/T、n=312、p<0.01、SEC 10-K、arXiv 等）。清理后消失＝疑似误删真数据，标出请人复核，**不以判据下降为准判成功**。
5. 红线不变：报告只呈现计数与集合变化，不输出「去味成功/失败」的判决——是否接受由人通读决定。

## 六类判据

| 判据 | 含义 | 例 |
|---|---|---|
| 三段式排比 | 不仅…而且…更 / 首先…其次…最后 | 不仅提效，而且降本，更改变行业 |
| 破折号堆叠 | 单句两个以上破折号插入 | 这项技术——颠覆传统——重塑格局 |
| 模糊归因 | 研究表明/数据显示/专家称，无主体 | 研究表明，比例高达 80% |
| 宣传性形容词 | 革命性/赋能/重塑格局/行业领先 | 开创未来、极致体验 |
| 抽象名词堆砌 | 维度/生态/闭环/抓手连用 | 在维度、生态、闭环上做顶层设计 |
| 空泛结尾 | 总之…值得关注/重要意义 | 综上所述，具有重要意义 |

## 误判边界

- 人写也常用三段式与破折号——判据是「值得看一眼」，不是「有罪」。
- 宣传词在行业分析里可能是准确术语，需结合上下文人工判断。
- 空泛结尾命中不等于全文空洞，只说明这一句信息量低。

详细规则见 `references/cues.md`。

## 自检

```bash
python3 scripts/annotate.py --self-test
```

7 条判据用例（含 1 条 P0 回归：原文含 ban 词仍应产出）+ 3 段端到端样例 + 1 组复验用例 + 红线静态检查。通过显示 `PASS 7/7（+复验 1 组）`。

## 依据与边界

判据表来自 2026-12-09 SkillHub 反查：「文章去AI味工具」dl=1,669,880、「一键去AI味工具」dl=257,557 属红海改写侧；付费区「AI味检测·人话改写」dl=48 ¥5.00 供给稀疏且全是改写。本 skill 取 humanizer 方法论的反转视角——不去味、只标凭什么判，把判定权从工具拿回给人。

## 资源

- `scripts/annotate.py` — 判据抽取、清单生成、复验比对、自检、红线拦截
- `references/cues.md` — 判据规则、误判边界、保护边界（反向豁免清单）
