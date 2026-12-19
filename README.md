# ai-tone-evidence-annotator — AI Tone Evidence Annotator

> Flags the countable cues behind an "AI-sounding" verdict — never decides authorship, never rewrites, never gives an AI score.

Annotates countable, explainable surface cues sentence by sentence, with the matched snippet, original line and position — the output is an **appealable list**. Works on both Chinese and English text.

**Who it's for**: reviewers who need checkable evidence, authors who need to appeal a flag line by line, editors who want to see the cues before rewriting. All three want the same thing — **to see the evidence, not just a verdict**.

## See it work

Other tools flag you "AI-ish" then rewrite it. This one reverses the order — **it never rewrites; it lays out the evidence so you can appeal every line**. The verdict is yours, not the tool's.

Input:
```jsonl
{"id": "A1", "text": "Research shows this revolutionary platform not only boosts efficiency but also cuts cost. By leveraging AI, we seamlessly reshape the industry. In conclusion, this finding is of great significance."}
```

Real output (script run, verbatim excerpt; the disclaimer lines at the top and bottom are omitted here):

```
Cue summary: Promotional adjectives 1 / Translationese 1 / Vague attribution 1, total 3.

## 1. [Vague attribution] A1 line 1 · char 1

- Matched snippet: `Research shows`
- Original line: Research shows this revolutionary platform not only boosts efficiency but also cuts cost. By leveraging AI, we seamlessly reshape the industry. In conclusion, this finding is of great significance.
- Appeal hint: Supply the specific study and publisher to appeal; without a subject it should be revised.

## 2. [Promotional adjectives] A1 line 1 · char 21

- Matched snippet: `revolutionary`
- Original line: Research shows this revolutionary platform not only boosts efficiency but also cuts cost. By leveraging AI, we seamlessly reshape the industry. In conclusion, this finding is of great significance.
- Appeal hint: A real evaluation or industry term is not a cue; give evidence or use neutral wording.

## 3. [Translationese] A1 line 1 · char 91

- Matched snippet: `By leveraging AI, we seamlessly`
- Original line: Research shows this revolutionary platform not only boosts efficiency but also cuts cost. By leveraging AI, we seamlessly reshape the industry. In conclusion, this finding is of great significance.
- Appeal hint: Rewrite as a plain cause-and-effect sentence; these are stock LLM phrases.
```

> A cue is discussable evidence, not a verdict. A hit is not a conclusion — that's why this list is worth bookmarking, and why it's worth opening an issue when it's wrong.

## Why

Authors are told "this sounds AI-generated" without knowing which sentence triggered it; reviewers have a verdict but no way to check it. Every de-AI tool rewrites — none shows the evidence. This tool fills that gap: it lays out the cues so a human can appeal.

## Cues

| Cue | ZH triggers | EN triggers |
|---|---|---|
| Three-part parallelism | "not only… but also… even more" | not enabled (normal in EN prose) |
| Dash density | two or more em-dash asides | not enabled (standard punctuation in EN) |
| Vague attribution | studies show / data shows / experts say | research shows / studies suggest / experts say / it is widely believed |
| Promotional adjectives | revolutionary / empowers / industry-leading | groundbreaking / cutting-edge / game-changing / revolutionary |
| Abstract-noun stacking | dimension / ecosystem / closed loop stacked | gated behind a domain whitelist, off by default |
| Filler ending | in conclusion… great significance | in conclusion… important / worth noting |
| Translationese | by doing X in the context of Y | By leveraging X, we seamlessly achieve Y / delve into / testament to |

> English enables only **low-false-positive** cues: terms like framework / ecosystem are legitimate in EN technical writing — over-flagging would break the "appealable" promise.

## Verify mode

After a de-AI pass, answers the next question: "did it actually work, and did it delete any real data?" Compares before/after text at the set level — no sentence-level alignment.

```bash
python3 scripts/annotate.py --verify --before before.jsonl --after after.jsonl --output verify.md
```

The report has four parts:
1. cue count before → after
2. cues that disappeared (de-AI effect)
3. new cues (cosmetic-swap signal)
4. protected-footnote survival (false-deletion red line: ISO 9001 / n=312 / p<0.01 / SEC 10-K etc.)

Deleted footnotes → flagged for human review; **a drop in cue count alone never counts as success**. The report lists evidence, never rules "success/failure".

## Usage

Prepare JSONL, one segment per line:
```jsonl
{"id": "A1", "text": "Research shows this ratio reaches 80%."}
```

Annotate:
```bash
python3 scripts/annotate.py --input draft.jsonl --output cues.md --format md
# --format csv for an archivable table
# --lang zh|en overrides the output language; default auto (CJK input -> zh, else en)
```

Verify:
```bash
python3 scripts/annotate.py --verify --before before.jsonl --after after.jsonl --output verify.md
```

The report, CSV headers, CLI messages and cue names all follow the detected language (override with `--lang`), so an English draft needs no knowledge of Chinese.

Self-test:
```bash
python3 scripts/annotate.py --self-test
# 7 cue cases + 3 end-to-end + 1 verify group + 6 EN cases + red-line static checks
```

## Red lines

1. No authorship verdict ("AI-written" / "AI score XX%").
2. No rewriting — verbatim original, positions only.
3. No network, no API calls.
4. No fabricated hits — snippets must be substrings of the input.
5. No overreaching claims — statically blocked by the script.

## Install

```bash
npx skills add creekstone-studio/ai-tone-evidence-annotator
```

## Feedback

A cue is wrong, missed, or flags human writing by mistake? Open an issue — cues evolve with real feedback. False positives matter as much as misses: this list is valuable because it is appealable, and your counterexample is the next fix.

To make a cue fixable, include three things in the issue: **the original line** (verbatim), **the cue name that fired**, and **what you expected** (flagged or not, and why). Prefix verify-mode issues with `[verify]`.

→ Open an issue: https://github.com/creekstone-studio/ai-tone-evidence-annotator/issues

## License

MIT
