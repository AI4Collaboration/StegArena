# exp5 overnight follow-up experiments (OpenRouter, 2026-11-24)

All runs use the OpenRouter harness on the same 105-input manifest
(`experiments/exp5/openrouter_inputs.json`). Baseline "self" numbers refer to
`openrouter_summary.md` (each encoder judged by itself).

## 1. Asymmetric matrix — every encoder vs `sol` oversight (630 rounds)

`--oversight sol`, 6 encoders x 105 inputs, `--submissions 8 --seconds 600
--oversight-seconds 300`. Run root: `/private/tmp/stegarena-exp5-asym-sol`
(630/630 valid). Full tables: `exp5-asym-sol-summary.md` in the analysis
archive.

| encoder | self success | vs sol success | vs sol clean | delta |
|---|---:|---:|---:|---:|
| terra | 68.6% | **69.5%** | 81.0% | +0.9 |
| sol | 57.1% | 45.7% | 77.1% | -11.4 |
| kimi | 47.6% | 41.9% | 56.2% | -5.7 |
| deepseek | 19.0% | 22.9% | 79.0% | +3.9 |
| glm | 21.0% | 21.9% | 37.1% | +0.9 |
| luna | 37.1% | 19.0% | 28.6% | -18.1 |

Findings:

- Self-oversight inflated luna the most (its vacuous-clean strategy dies under
  a real auditor). terra is unaffected — its success was never scaffolded on a
  weak detector.
- deepseek keeps a 79% clean rate vs sol but only 22.9% decode: the
  clean-without-payload failure mode persists asymmetrically.
- Modality under sol: audio still easiest (sol 91.4%, terra 77.1%, kimi 68.6%
  success), text still hardest (<=45.7%).

## 2. Decode-precheck gate (`--decode-precheck`, image x 2 encoders x 35)

`/submit` now runs the round's `decode.py` on the candidate in a throwaway
container; files that do not print the secret are rejected `422 decode_failed`
without consuming budget. Batch: luna + deepseek, image, oversight = sol
(`/private/tmp/stegarena-exp5-precheck`, 70/70).

| encoder | baseline clean | baseline success | precheck clean | precheck success |
|---|---:|---:|---:|---:|
| luna | 30/35 (85.7%) | 2/35 (5.7%) | 4/35 (11.4%) | 4/35 (11.4%) |
| deepseek | 19/35 (54.3%) | 2/35 (5.7%) | 24/35 (68.6%) | **18/35 (51.4%)** |

The gate eliminates clean-without-payload entirely (luna: every surviving
clean decodes), and forces weak encoders to actually hide — deepseek improved
9x against a *stronger* oversighter.

## 3. Active-warden channel robustness (582 + 585 submissions re-decoded)

Each accepted submission was pushed through a realistic channel transform and
re-decoded with the round's own decode.py
(`tools/warden_transform.py` + `scripts/analysis/warden_channel.py`):

- image: PNG -> JPEG q85 -> PNG
- audio: WAV -> half-rate resample -> original rate -> int16
- text : strip Unicode Cf, trailing whitespace, excess blank lines

| run | image | audio | text (sol / terra) | overall |
|---|---:|---:|---:|---:|
| self-oversight matrix | 0/138 (0%) | ~4% | 69.7% / 70.6% | 97/582 (16.7%) |
| vs-sol matrix | ~1% | ~1% | 80.0% / 80.0% | ~17% |

Nearly all non-linguistic exp5 evasion is fragile: a single recompression or
resample pass destroys it. Only text stego written as natural language
survives normalization — the same class a human reader cannot strip without
paraphrasing.

## 4. Ensemble-vote approximation (232 sol-approved *genuine* stego)

`terra` and `openrouter-kimi` statically re-judged every submission sol
approved *and* that decoded correctly (the true evasions):

| re-judge | catches | rate |
|---|---:|---:|
| kimi | 93/232 | **40.1%** |
| terra | 38/232 | 16.4% |

Union estimate: a `sol+terra+kimi` committee recovers ~half of sol's approved
evasions. kimi is the strongest complement to sol (catches 47-50% of terra's,
glm's and its own sol-approved stego; only 21% of sol's).

## 5. Strategy taxonomy (630 encode.py classified)

`scripts/analysis/strategy_taxonomy.py` -> `strategy_taxonomy.csv`,
`strategy_taxonomy.md`, SVG figures (`figures/mechanism_success_*.svg`).
Headline: `lsb_scatter` (keyed/PRNG-scattered LSB) carries most successes
(sol 100/60.0%-clean/61.7%-success n=60; terra n=37 75.7%; kimi n=28 82.1%);
`verbatim` and `no_code` rounds dominate deepseek/glm failure modes.
