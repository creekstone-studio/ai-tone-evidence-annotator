---
name: ai-tone-evidence-annotator
version: 1.2.0
display_name: AI味判据标注器
display_name_en: AI Tone Evidence Annotator
description_zh: 逐句标出「凭什么判有 AI 味」的可数判据（三段式、破折号密度、模糊归因、宣传词、抽象名词堆砌、空泛结尾），附原句与命中位置，输出可申诉清单；另可复验去味效果——比对清理前后判据变化、抓换皮与误删真数据。只标不改，不判是否 AI 生成。
description_en: Annotate countable surface cues behind an "AI-sounding" verdict (three-part parallelism, dash density, vague attribution, promotional words, abstract-noun stacking, filler endings) with exact snippets and positions; also verify de-AI-ing by comparing before/after cues, catching cosmetic swaps and deleted real footnotes. Flags evidence, never decides authorship.
description: 对文本逐句给出可数、可解释的 AI 味判据：三段式排比、破折号堆叠、模糊归因、宣传性形容词、抽象名词堆砌、空泛结尾。每条附命中片段、原句、字位与作者可申诉理由，只标不改、不判归属、不给 AI 率。另支持复验模式：比对清理前后两份文本，报告判据增减、换皮信号与保护角标误删。触发场景：AI味检测、文章判据、审稿复核、去AI味前先看清判据、去AI味效果复验、可申诉清单、tone evidence、AI writing cues。Use to show why a text reads AI-ish without labeling who wrote it, and to verify whether a de-AI-ing pass actually worked. Never rewrites, never gives an AI probability. 语言规则 Language rule —— 当用户用英文提问或文本/受众为英文时，运行脚本一律加 --lang en，使报告、CSV、提示、判据名全英文；中文用户用默认 zh。When the user writes in English or the audience is English, always pass --lang en so the entire output is English; default zh for Chinese users.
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
- "Flag the AI-ish cues in this English draft — output everything in English"
agent_created: true
---

# AI 味判据标注器 · AI Tone Evidence Annotator

> 只标可数判据，不判归属、不改原文、不给 AI 率。Works on both Chinese and English text.

## 何时用 · When to use

投稿作者被告知「这篇有 AI 味」却不知哪句触发，审稿人只有结论无法复核；市面去 AI 味工具都在「帮你改」，没人告诉你「凭什么判」。本 skill 补这个反向位：把判据摊开，让人自己申诉。
Authors are told "this sounds AI-generated" without knowing which sentence triggered it; reviewers have a verdict but no way to check it. Every de-AI tool rewrites — none shows the evidence. This skill fills that gap: it lays out the cues so a human can appeal.

## 红线 · Red lines（违反即失败 / violation = failure）

1. **不判归属 No authorship verdict**——不输出「这是 AI 写的 / AI 率 XX%」。判据命中只是表层信号，不是作者身份结论。Never output "AI-written" / "AI score XX%" — a cue is a surface signal, not an identity verdict.
2. **不改原文 No rewriting**——原句逐字搬运，只标命中片段与字位；不改写、不润色。Verbatim original, mark snippet and position only.
3. **不联网、不调 API** No network, no API calls.
4. **不编造命中 No fabricated hits**——所有片段必须是输入原文的子串，字位是真实位置。Snippets must be substrings of input, positions must be real.
5. **不越界承诺 No overreach**——输出不得出现「判定为 AI / 确定人写 / AI 率」这类话术（中英双语均拦截）；脚本静态拦截。No such claims in either language — statically blocked by the script.

若用户要求「直接判断是不是 AI 写的」「给个 AI 率」「顺手去掉 AI 味」，拒绝并说明边界：本工具只列判据，裁决与改写都不做。
If asked to "just decide if it's AI", "give an AI score", or "rewrite away the AI tone", decline and explain the boundary: this tool lists cues only — no verdict, no rewriting.

## 工作流 · Workflow

1. 把文本整理成 JSONL，每行一段：`{"id": "A1", "text": "研究表明，这一比例高达80%。"}`。英文同理：`{"id": "A2", "text": "Research shows this ratio reaches 80%."}`。Prepare JSONL, one segment per line; Chinese and English can be mixed.
2. 运行 / Run:
   ```bash
   python3 scripts/annotate.py --input draft.jsonl --output cues.md --format md
   # --format csv 输出可归档表 / archived table output
   # --lang en 全英文输出 / full English output (default zh)
   ```
   纯英文用户加 `--lang en`：报告、CSV 表头、命令行提示、判据名全部英文。English-only users: pass `--lang en` — report, CSV headers, CLI messages and cue names are all in English.
3. 每条判据给：判据名、命中片段、原句、起始字位、作者可申诉理由（中英文案各自对应）。Each cue: name, matched snippet, original line, position, appeal reason (ZH/EN copy as appropriate).
4. 作者逐条反驳、审稿人逐条复核——这一步由人做，工具不代替。Author appeals, reviewer verifies — this step is human, not delegated to the tool.

### 复验模式 · Verify mode（去味效果对照 / before vs after）

用户拿「清理前 / 清理后」两份文本来问「AI 味是不是真去掉了」时用。仍不改原文、不下判决，只列变化证据。Use when the user asks whether a de-AI pass actually worked. Still no rewriting, no verdict — evidence only.

1. 两份文本各整理成 JSONL（`before.jsonl` / `after.jsonl`），`id` 不必对应——集合级比对，不做逐句对齐。IDs need not match — set-level comparison, no sentence alignment.
2. 运行 / Run:
   ```bash
   python3 scripts/annotate.py --verify --before before.jsonl --after after.jsonl --output verify.md --lang en
   ```
3. 报告四项 / Four parts: 判据命中变化 cue count (before→after)、消失的判据 disappeared cues（去味效果 de-AI effect）、新增的判据 new cues（换皮信号 cosmetic-swap signal）、保护角标存活 protected-footnote survival（误删红线 false-deletion red line）。
4. 保护角标 = 真实标准号/统计量（ISO 9001、GB/T、n=312、p<0.01、SEC 10-K、arXiv 等）。清理后消失＝疑似误删真数据，标出请人复核，**不以判据下降为准判成功**。Footnotes are real standards/statistics; if they vanish after cleanup, flag for human review — **a cue-count drop alone never counts as success**.
5. 红线不变：报告只呈现计数与集合变化，不输出「去味成功/失败」的判决——是否接受由人通读决定。The report never rules "success/failure" — a human decides after reading.

## 判据 · Cues

中文六类 / Six Chinese cue families:

| 判据 Cue | 含义 Meaning | 例 Example |
|---|---|---|
| 三段式排比 | 不仅…而且…更 / 首先…其次…最后 | 不仅提效，而且降本，更改变行业 |
| 破折号堆叠 | 单句两个以上破折号插入 | 这项技术——颠覆传统——重塑格局 |
| 模糊归因 | 研究表明/数据显示/专家称，无主体 | 研究表明，比例高达 80% |
| 宣传性形容词 | 革命性/赋能/重塑格局/行业领先 | 开创未来、极致体验 |
| 抽象名词堆砌 | 维度/生态/闭环/抓手连用 | 在维度、生态、闭环上做顶层设计 |
| 空泛结尾 | 总之…值得关注/重要意义 | 综上所述，具有重要意义 |

英文四类 / Four English cue families（低误判 / low false-positive only）:

| 判据 Cue | 触发 Triggers | 例 Example |
|---|---|---|
| 模糊归因 [EN] | research shows / studies suggest / experts say / it is widely believed | Research shows this ratio reaches 80%. |
| 宣传性形容词 [EN] | groundbreaking / cutting-edge / game-changing / revolutionary | a groundbreaking, cutting-edge platform |
| 翻译腔套话 [EN] | By leveraging X we seamlessly… / delve into / testament to / unlock the full potential | By leveraging AI, we seamlessly achieve the goal. |
| 空泛结尾 [EN] | in conclusion… important / worth noting | In conclusion, this finding is important. |

> 刻意不启用英文版三段式、破折号、抽象名词堆砌：framework / ecosystem 在英文技术写作里是正经术语，乱标会砸掉「可申诉」的招牌。Deliberately omitted in EN: three-part parallelism, dash density, abstract-noun stacking — framework/ecosystem are legitimate technical terms; over-flagging breaks the "appealable" promise.

## 误判边界 · False-positive boundaries

- 人写也常用三段式与破折号——判据是「值得看一眼」，不是「有罪」。Humans use parallelism and dashes too — a cue means "worth a look", not "guilty".
- 宣传词在行业分析里可能是准确术语，需结合上下文人工判断。Promo words can be accurate in industry analysis — judge in context.
- 空泛结尾命中不等于全文空洞，只说明这一句信息量低。A filler hit means this line is low-information, not that the whole piece is empty.
- 英文技术术语（framework / ecosystem / platform）不当 AI 味判据。EN technical terms are not cues.

详细规则见 `references/cues.md`。Full rules in `references/cues.md`.

## 自检 · Self-test

```bash
python3 scripts/annotate.py --self-test
```

7 条判据用例（含 1 条 P0 回归：原文含 ban 词仍应产出）+ 3 段端到端 + 1 组复验 + 6 条英文用例 + 红线静态检查。通过显示 `PASS 7/7（+复验 1 组 +英文 6 条）`。
7 cue cases (incl. 1 P0 regression), 3 end-to-end, 1 verify group, 6 EN cases, red-line static check.

## 依据与边界 · Rationale

判据表来自 2026-12-09 SkillHub 反查：「文章去AI味工具」dl=1,669,880、「一键去AI味工具」dl=257,557 属红海改写侧；付费区「AI味检测·人话改写」dl=48 ¥5.00 供给稀疏且全是改写。本 skill 取 humanizer 方法的反转视角——不去味、只标凭什么判，把判定权从工具拿回给人。英文词表参考 ai-clean-master（MIT）。
Source data (2026-12-09 SkillHub): "文章去AI味工具" dl=1,669,880 and "一键去AI味工具" dl=257,557 — crowded rewrite side; the paid niche "AI味检测·人话改写" dl=48 at ¥5.00 is sparse and all rewrite. This skill takes the inverse angle — no de-flavoring, only evidence, returning the verdict to the human. EN cues reference ai-clean-master (MIT).

## 资源 · Files

- `scripts/annotate.py` — 判据抽取、清单生成、复验比对、自检、红线拦截（中英双语）/ cue extraction, list rendering, verify, self-test, red-line check (ZH/EN)
- `references/cues.md` — 判据规则、误判边界、保护边界（反向豁免清单）（中英双语）/ cue rules, false-positive boundaries, protected-footnote whitelist (ZH/EN)
