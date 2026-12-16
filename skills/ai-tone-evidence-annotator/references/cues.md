# AI 味判据规则与误判边界 · Cue Rules & False-Positive Boundaries

## 判据不是裁决 · A cue is not a verdict

六类中文判据 + 四类英文判据都是**表层可数特征**，机器能稳定识别，但都不能单独证明作者身份。命中判据 = 「这一句值得人看一眼」，不等于「这是 AI 写的」。输出里每条都带「作者可申诉」理由，就是为了让反向举证和正向指控一样容易。

Six ZH cue families + four EN cue families are **countable surface features** — machine-detectable, but none alone proves authorship. A hit means "worth a look", not "AI-written". Every cue carries an appeal reason so rebuttal is as easy as accusation.

## 中文六类判据 · Six Chinese cue families

1. **三段式排比 Three-part parallelism**：`不仅…而且…更`、`首先…其次…最后`、`一方面…另一方面…同时`。人写的议论文也大量使用；命中只说明句式工整，需看是否空洞。Common in human argumentative writing; a hit only means parallel structure — check for emptiness.
2. **破折号堆叠 Dashed inserts**：单句内两个以上破折号插入。部分作者固有文风如此；命中后应看插入内容是否有实质信息。May be a personal style; check whether inserts carry substance.
3. **模糊归因 Vague attribution**：研究表明 / 数据显示 / 专家称 / 众所周知 / 据统计，无具体主体。这类最该改——不是因为像 AI，而是因为不可复核。补上研究标题与发布方即可申诉。No concrete subject. Should be revised not because it "sounds AI", but because it is unverifiable — supply the study and publisher to appeal.
4. **宣传性形容词 Promotional adjectives**：革命性 / 颠覆性 / 开创性 / 重塑格局 / 赋能 / 深度融合 / 行业领先 / 生态闭环 / 重磅 / 完美。行业术语或真实评价不算；给出依据或换中性表述即可。Industry terms or genuine evaluations don't count — give evidence or use neutral wording.
5. **抽象名词堆砌 Abstract-noun stacking**：维度 / 生态 / 闭环 / 抓手 / 范式 / 底层逻辑 / 方法论 / 价值链 / 顶层设计 中两个以上连用。补具体事例或删冗余即可。Two or more in a row — add concrete examples or cut redundancy.
6. **空泛结尾 Filler ending**：总之 / 综上所述 + 重要意义 / 值得关注 / 启示。改成具体结论即可。Rewrite as a concrete conclusion.

## 英文四类判据 · Four English cue families

只启用**低误判**判据；刻意不启用三段式、破折号、抽象名词堆砌（framework / ecosystem 在英文技术写作里是正经术语）。英文词表参考 ai-clean-master（MIT）。
Only **low-false-positive** cues are enabled. Deliberately omitted: parallelism, dash density, abstract-noun stacking (framework/ecosystem are legitimate EN technical terms). EN wordlist adapted from ai-clean-master (MIT).

1. **模糊归因 [EN] Vague attribution**：`research shows` / `studies suggest` / `experts say` / `it is widely believed` / `according to research` / `data shows`。补上具体研究与发布方即可申诉。Supply the specific study and publisher to appeal.
2. **宣传性形容词 [EN] Promotional adjectives**：`groundbreaking` / `cutting-edge` / `game-changing` / `revolutionary` / `paradigm shift` / `best-in-class` / `world-class` / `unprecedented` / `transformative` / `state-of-the-art`。真实评价或行业术语不算；给依据或换中性表述。Real evaluation or industry term doesn't count — give evidence or neutralize.
3. **翻译腔套话 [EN] Translationese**：`By leveraging X, we seamlessly achieve Y` / `delve into` / `testament to` / `rich tapestry` / `unlock the full potential` / `in today's fast-paced world`。改成平实的主谓宾因果句。Rewrite as plain cause-and-effect.
4. **空泛结尾 [EN] Filler ending**：`in conclusion` / `to summarize` / `in summary` / `overall` + `important` / `significant` / `worth noting` / `valuable`。改成具体结论。Rewrite as a concrete conclusion.

## 误判边界 · False-positive boundaries（写在输出里 / shown in output）

- 本工具不判定真伪、不判定作者、不计算 AI 率。No truth/autorship verdict, no AI rate.
- 判据命中数多≠AI 写的；命中数少≠人写的。More hits ≠ AI-written; fewer ≠ human-written.
- 每条判据都给出「作者可申诉」理由，作者逐条反驳优先于工具结论。Every cue has an appeal reason; author rebuttal takes priority over tool output.
- 人写也常用三段式与破折号；英文技术术语（framework / ecosystem / platform）不当判据。Humans use parallelism/dashes; EN technical terms are not cues.

## 保护边界 · Protected boundary（反向清单 / reverse list，不是第七类判据 / not a 7th cue）

前几类判据标「哪里可疑」，这一节反过来标「哪里绝对不能动」。命中下面任一项＝这是真实信息，不是 AI 味，标注与后续清理都必须放过。
The cue families above mark "what looks suspicious"; this section marks "what must never be touched". A match below = real information, not AI-ish — both annotation and cleanup must leave it alone.

**四类受保护角标 Four classes of protected footnotes**（来源：ai-clean-master 行业角标保护规则，MIT，2026-11；只取判据，不取其清理执行 / cues only, not its cleanup code）：

1. **法定 / 行业标准号 Legal / industry standards**：`ISO 9001`、`GB/T 1184-K`、`ISO 13849-1 PLd`、`IEC 61131-3`、`ASTM A36`。
2. **临床 / 生物统计 Clinical / biostatistics**：样本量与显著性 `n=312`、`p<0.01`、`95% CI [1.12, 1.45]`、监管号 `FDA 510(k)`、`国械注准…`。
3. **财务 / 监管披露 Financial / regulatory disclosure**：`Non-GAAP`、`SEC Form 10-K`、`EBITDA`、`Source: Wind / Bloomberg`、`过往业绩不代表未来收益`。
4. **学术 / 双碳引用 Academic / carbon accounting**：`Scope 1/2/3`、`ISO 14064`、`tCO2e`、`LCOE`、`IEEE/ACM/arXiv` 引文、基金项目编号。

**用法 Usage**：
- 标注时，这些位置即使长得像「凑数小字」或「假大空角标」，也不得列入可疑清单。Never list these as suspicious, even if they look like filler or decorative badges.
- 复验模式（清理前后对比）中，这些角标必须清理前后都在；消失＝误删真数据，判为去味失败，而非成功。In verify mode they must survive cleanup; disappearance = false deletion = de-AI failure, not success.
- 只剥掉它们背后的塑料装饰框，文字内容保留。Strip only the decorative box, keep the text.

**为什么单独列 Why separate**：正向判据是怀疑，保护边界是豁免。缺了后者，工具会「宁可错杀」，把真数据当 AI 味——这恰恰违背本工具「不判定真伪、判定权交还人」的原则。Cues are suspicion; the protected boundary is exemption. Without it the tool would rather wrongly flag than miss — exactly what this tool refuses to do.

---

## 与同类工具的分工 · Division of labour

去 AI 味工具（改）与本工具（标）是两道工序：先用本工具拿到判据清单，作者申诉或修订后，再决定是否用改写工具。本工具不进入改写环节。
De-AI tools (rewrite) and this tool (annotate) are two steps: get the cue list here, the author appeals or revises, then decides whether to use a rewriter. This tool never enters the rewriting step.
