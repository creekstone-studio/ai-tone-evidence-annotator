---
name: ai-tone-evidence-annotator
version: 1.2.0
display_name_en: AI Tone Evidence Annotator
description_en: Annotate countable surface cues behind an "AI-sounding" verdict (three-part parallelism, dash density, vague attribution, promotional words, abstract-noun stacking, filler endings) with exact snippets and positions; also verify de-AI-ing by comparing before/after cues, catching cosmetic swaps and deleted real footnotes. Flags evidence, never decides authorship.
description: Flags countable, explainable surface cues behind an "AI-sounding" verdict sentence by sentence — three-part parallelism, dash density, vague attribution, promotional adjectives, abstract-noun stacking, filler endings — with the matched snippet, original sentence, position and an author rebuttal note. Flags evidence only: never rewrites, never labels authorship, gives no AI score. Also runs a verify mode comparing before/after drafts — cue deltas, cosmetic-swap signals and deleted protected footnotes. Triggers: AI tone check, writing evidence, reviewer appeal list, de-AI verification, tone evidence, AI writing cues. Works on Chinese and English text; output language follows the input (override with --lang zh|en).
examples_en:
- "Flag which sentences read AI-ish in this draft, with the exact cues"
- "Give me an appealable list of tone cues for a reviewer to check"
- "Before rewriting, show me the evidence behind the AI-tone verdict"
- "Here are the before and after drafts — verify whether the de-AI-ing worked and no real footnotes were lost"
- "Flag the AI-ish cues in this English draft — output everything in English"
agent_created: true
---

# AI Tone Evidence Annotator

> Countable cues only: no authorship verdict, no rewriting, no AI score. Works on both Chinese and English text.

## When to use

Authors are told "this sounds AI-generated" without knowing which sentence triggered it; reviewers have a verdict but no way to check it. Every de-AI tool rewrites — none shows the evidence. This skill fills that gap: it lays out the cues so a human can appeal.

## Red lines (violation = failure)

1. **No authorship verdict** — never output "AI-written" / "AI score XX%"; a cue is a surface signal, not an identity verdict.
2. **No rewriting** — verbatim original; mark snippet and position only.
3. **No network, no API calls.**
4. **No fabricated hits** — snippets must be substrings of the input, positions must be real.
5. **No overreach** — no "flagged as AI / confirmed human / AI score" phrasing in either language; statically blocked by the script.

If asked to "just decide if it's AI", "give an AI score", or "rewrite away the AI tone", decline and explain the boundary: this tool lists cues only — no verdict, no rewriting.

## Workflow

1. Prepare JSONL, one segment per line:
   `{"id": "A1", "text": "This ratio reaches 80%, as the data shows."}` — Chinese and English can be mixed.
2. Run:
   ```bash
   python3 scripts/annotate.py --input draft.jsonl --output cues.md --format md
   # --format csv for an archivable table
   # --lang en|zh forces the output language; default auto (CJK input -> zh, else en)
   ```
   The report, CSV headers, CLI messages and cue names all follow the detected language; pass `--lang zh` or `--lang en` to override.
3. Each cue reports: cue name, matched snippet, original line, position, appeal reason.
4. Author appeals, reviewer verifies — this step is human, not delegated to the tool.

### Verify mode (before vs after)

Use when the user asks whether a de-AI pass actually worked. Still no rewriting, no verdict — evidence only.

1. Put both drafts into JSONL (`before.jsonl` / `after.jsonl`). IDs need not match — set-level comparison, no sentence alignment.
2. Run:
   ```bash
   python3 scripts/annotate.py --verify --before before.jsonl --after after.jsonl --output verify.md
   ```
3. The report has four parts: cue count (before→after), disappeared cues (de-AI effect), new cues (cosmetic-swap signal), protected-footnote survival (false-deletion red line).
4. Protected footnotes are real standards/statistics (ISO 9001, n=312, p<0.01, SEC 10-K, arXiv, etc.). If they vanish after cleanup, flag for human review — **a cue-count drop alone never counts as success**.
5. The red line stands: the report presents counts and set changes only and never rules "success/failure" — a human decides after reading.

## Cues

Six Chinese cue families:

| Cue | Meaning | Example |
|---|---|---|
| three-part parallelism | "not only… but also… even more" / "first… second… finally" | "boosts efficiency, cuts cost, reshapes the industry" |
| dash density | two or more em-dash asides in one sentence | "This tech — disrupts tradition — reshapes the field" |
| vague attribution | studies show / data shows / experts say, no named source | "studies show the ratio reaches 80%" |
| promotional adjectives | revolutionary / empowers / industry-leading | "pioneers the future, ultimate experience" |
| abstract-noun stacking | dimension / ecosystem / closed loop / lever stacked | "top-level design across dimension, ecosystem, closed loop" |
| filler endings | in conclusion… worth noting / of great significance | "In summary, it is of great significance" |

Four English cue families (low false-positive only):

| Cue | Triggers | Example |
|---|---|---|
| vague attribution [EN] | research shows / studies suggest / experts say / it is widely believed | Research shows this ratio reaches 80%. |
| promotional adjectives [EN] | groundbreaking / cutting-edge / game-changing / revolutionary | a groundbreaking, cutting-edge platform |
| translationese [EN] | By leveraging X we seamlessly… / delve into / testament to / unlock the full potential | By leveraging AI, we seamlessly achieve the goal. |
| filler endings [EN] | in conclusion… important / worth noting | In conclusion, this finding is important. |

> Deliberately omitted in English: three-part parallelism, dash density, abstract-noun stacking — framework / ecosystem are legitimate technical terms; over-flagging would break the "appealable" promise.

## False-positive boundaries

- Humans use parallelism and dashes too — a cue means "worth a look", not "guilty".
- Promo words can be accurate in industry analysis — judge in context.
- A filler hit means this line is low-information, not that the whole piece is empty.
- English technical terms (framework / ecosystem / platform) are not cues.

Full rules in `references/cues.md`.

## Self-test

```bash
python3 scripts/annotate.py --self-test
```

7 cue cases (including 1 P0 regression: text containing a banned word must still produce output) + 3 end-to-end samples + 1 verify group + 6 English cases + red-line static checks. The last line reports `PASS 7/7` plus the verify group and 6 English cases.

## Rationale

The cue tables come from a 2026-12-09 reverse-lookup of the "de-AI" tool ecosystem: rewriting is crowded and the evidence side is sparse and all about rewriting. This skill takes the inverse angle — no de-flavoring, only evidence, returning the verdict to the human. English cues are adapted from ai-clean-master (MIT).

## Files

- `scripts/annotate.py` — cue extraction, list rendering, verify, self-test, red-line check (ZH/EN)
- `references/cues.md` — cue rules, false-positive boundaries, protected-footnote whitelist (EN)
