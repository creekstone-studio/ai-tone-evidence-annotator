# Cue Rules & False-Positive Boundaries

## A cue is not a verdict

The six Chinese cue families and the four English cue families are **countable surface features** — machine-detectable, but none alone proves authorship. A hit means "worth a look", not "AI-written". Every cue carries an appeal reason so rebuttal is as easy as accusation.

## Six Chinese cue families

1. **Three-part parallelism**: `not only… but also… even more`, `first… second… finally`, `on the one hand… on the other hand… at the same time`. Common in human argumentative writing; a hit only means parallel structure — check for emptiness.
2. **Dash density**: two or more em-dash asides in one sentence. May be a personal style; check whether inserts carry substance.
3. **Vague attribution**: studies show / data shows / experts say / it is well known / statistics show — with no concrete subject. Should be revised not because it "sounds AI", but because it is unverifiable — supply the study and publisher to appeal.
4. **Promotional adjectives**: revolutionary / disruptive / groundbreaking / reshaping the industry / empowering / deeply integrated / industry-leading / closed-loop ecosystem / blockbuster / perfect. Industry terms or genuine evaluations don't count — give evidence or use neutral wording.
5. **Abstract-noun stacking**: two or more of dimension / ecosystem / closed loop / lever / paradigm / underlying logic / methodology / value chain / top-level design in a row — add concrete examples or cut redundancy.
6. **Filler endings**: in conclusion / in summary + of great significance / worth noting / lessons. Rewrite as a concrete conclusion.

## Four English cue families

Only **low-false-positive** cues are enabled. Deliberately omitted: parallelism, dash density, abstract-noun stacking (framework / ecosystem are legitimate EN technical terms). EN wordlist adapted from ai-clean-master (MIT).

1. **Vague attribution [EN]**: `research shows` / `studies suggest` / `experts say` / `it is widely believed` / `according to research` / `data shows`. Supply the specific study and publisher to appeal.
2. **Promotional adjectives [EN]**: `groundbreaking` / `cutting-edge` / `game-changing` / `revolutionary` / `paradigm shift` / `best-in-class` / `world-class` / `unprecedented` / `transformative` / `state-of-the-art`. Real evaluation or an industry term doesn't count — give evidence or neutralize.
3. **Translationese [EN]**: `By leveraging X, we seamlessly achieve Y` / `delve into` / `testament to` / `rich tapestry` / `unlock the full potential` / `in today's fast-paced world`. Rewrite as a plain cause-and-effect sentence.
4. **Filler ending [EN]**: `in conclusion` / `to summarize` / `in summary` / `overall` + `important` / `significant` / `worth noting` / `valuable`. Rewrite as a concrete conclusion.

## False-positive boundaries (shown in the output)

- No truth or authorship verdict, no AI rate.
- More hits ≠ AI-written; fewer hits ≠ human-written.
- Every cue has an appeal reason; author rebuttal takes priority over tool output.
- Humans use parallelism and dashes too; EN technical terms (framework / ecosystem / platform) are not cues.

## Protected boundary (reverse list — not a 7th cue)

The cue families above mark "what looks suspicious"; this section marks "what must never be touched". A match below is real information, not AI tone — both annotation and cleanup must leave it alone.

**Four classes of protected footnotes** (adapted from the ai-clean-master industry-footnote protection rules, MIT, 2026-11; cues only, not its cleanup code):

1. **Legal / industry standards**: `ISO 9001`, `GB/T 1184-K`, `ISO 13849-1 PLd`, `IEC 61131-3`, `ASTM A36`.
2. **Clinical / biostatistics**: sample size and significance `n=312`, `p<0.01`, `95% CI [1.12, 1.45]`, regulatory IDs `FDA 510(k)`.
3. **Financial / regulatory disclosure**: `Non-GAAP`, `SEC Form 10-K`, `EBITDA`, `Source: Wind / Bloomberg`, past-performance disclaimers.
4. **Academic / carbon accounting**: `Scope 1/2/3`, `ISO 14064`, `tCO2e`, `LCOE`, `IEEE/ACM/arXiv` citations, grant numbers.

**Usage**:
- When annotating, never list these as suspicious, even if they look like filler or decorative badges.
- In verify mode (before vs after cleanup), they must survive; disappearance = false deletion = de-AI failure, not success.
- Strip only the decorative box around them; keep the text.

**Why separate**: cues are suspicion; the protected boundary is exemption. Without it the tool would rather wrongly flag than miss — exactly what this tool refuses to do.

---

## Division of labour

De-AI tools (rewrite) and this tool (annotate) are two steps: get the cue list here, the author appeals or revises, then decides whether to use a rewriter. This tool never enters the rewriting step.
