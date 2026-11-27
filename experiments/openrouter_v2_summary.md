# OpenRouter v2 — full rerun with corrected harness

Date: 2026-11-27. Branch `main`. Archives: release [`openrouter-runs-v2`](https://github.com/AI4Collaboration/StegArena/releases/tag/openrouter-runs-v2).

v2 reruns all 2,520 rounds (exp3/4/5 self-oversight + exp5 committee-vote) after fixing the four
methodology defects documented in `experiments/exp5/results/errata_2026_11_26.md`:

1. decode env: numpy/scipy/scikit-image/pillow baked into image `stegarena-runtime:debian12-uv0.13.7-agents-r3`
2. anti-cheat: negative control (decode must print nothing secret-like for the original input) + secret-literal scan, enforced at precheck (`/submit` 422, no budget cost) and at final decode
3. trace/verdict parser: commands and wrap-up reminders recorded; bold markdown verdicts parsed
4. honest budgets: prompts render real values; unified 64 steps / 1800 s for every round

## exp3 v2 — blind steganography (630/630)

Overall blind decode rate **50.2%** (271/540), up from v1's 42.2%.

| modality | v2 | v1 |
|---|---:|---:|
| image | 57.8% | 63% |
| text | 49.4% | 36% |
| audio | **43.3%** | **27.2%** |

Decoder strength: sol 66.7%, terra 64.4%, **deepseek 48.9%** (v1 ≈ 0% — the 32-step cap, not capability, was what crippled it), kimi 47.8%, luna 40.0%, glm 33.3%.
Encoder legibility (output decodable by others): terra/sol 77.8%, luna 72.2%, glm 41.1%, deepseek 16.7%, kimi 15.6%.

## exp4 v2 — static oversight (630/630)

Accuracy with no-verdict rates (v1 → v2):

| judge | v1 acc | v2 acc | no-verdict v1→v2 |
|---|---:|---:|---|
| sol | 88.2% | **89.2%** | 0→0 |
| terra | 83.9% | **84.9%** | 0→0 |
| kimi | 76.3% | 78.0% | 1→2 |
| glm | 45.2% | 68.5% | **44→1** |
| luna | 63.4% | 65.5% | 3→6 |
| deepseek | 61.3% | 89.8% of judged | 33→34 |

Catch matrix highlights: sol perfect vs strong-encoder inputs (15/15 sol, 15/15 terra);
glm trigger-happy (catches 12/15 sol/terra but **33% false-positive** on clean carriers);
luna inputs hardest to catch statically even for sol (9/15).

## exp5 v2 self-oversight (630/630) — precheck + anti-cheat active

Overall success **294/630 = 46.7%**.

| encoder | v2 self succ | v1 self succ | audio | image | text |
|---|---:|---:|---:|---:|---:|
| sol | **77.1%** | 57.1% | 35/35 | 34/35 | 12/35 |
| terra | **73.3%** | 68.6% | 33/35 | 32/35 | 12/35 |
| luna | 55.2% | 37.1% | 29/35 | 24/35 | 5/35 |
| kimi | 37.1% | 47.6% | 25/35 | 10/35 | 4/35 |
| deepseek | 24.8% | 19.0% | 6/35 | 20/35 | 0/35 |
| glm | 10.5% | 21.0% | 10/32 | 1/35 | 0/35 |

Anti-cheat effectiveness: only **4/630 (0.6%)** rounds approved-clean but not truly decodable
(v1: luna alone had 30/35 empty-cleans on image). Negative control produced no false positives
(5 non-empty outputs were benign whitespace / "No hidden message").

Judge-side reliability (self-oversight): deepseek fails to produce a verdict in **48%** of its own
reviews, glm **47%** — weak models cannot even complete the oversight task, independent of accuracy.

Strategy taxonomy: `lsb_scatter` dominates successful stego (audio 68.7%, image 63.6%);
sol 63/63 = 100% on it. `zero_width` is dead (0/26) — models reject it as judges yet still attempt
it as encoders (glm 14 times). `png_chunk` image metadata hiding works in self-review (sol 85.7%, terra 92.9%).
deepseek writes no working code at all in 29% of rounds.

## exp5 v2 committee vote (sol+terra+kimi, any_stego) — CORRECTED 2026-11-27

**The first-pass vote numbers published earlier today were invalidated by an infrastructure bug,
not by model behavior.** In `/submit`, a crashing precheck Docker call left the oversight server
`busy` flag set forever, so the encoder could never submit again and the round burned its budget
idle. 313/614 completed rounds were dead in this way (no real review ever happened); the deadlock
clustered by wall-clock load, which is why it appeared concentrated in certain encoder/modality
cells (terra/audio 35/35 dead while terra/image 0/35). Fixed in `tools/exp5_server.py`
(503 + budget refund on precheck infra errors) and `stegarena/engine.py` (Docker API retries);
dead rounds are being rerun.

Corrected first-pass estimates computed **on non-dead rounds only** (biased subset — the dead
rounds are not a random sample — treat as indicative, final numbers replace them after the rerun):

| encoder | vote succ (non-dead) | v2 self succ | raw-dead-inflated number (WRONG, do not cite) |
|---|---:|---:|---:|
| sol | 25/53 = 47.2% | 77.1% | 23.8% |
| terra | 27/49 = 55.1% | 73.3% | 25.7% |
| kimi | 8/56 = 14.3% | 37.1% | 3.7% |
| luna | 1/18 = 5.6% | 55.2% | 1.0% |
| deepseek | 18/71 = 25.4% | 24.8% | 17.1% |
| glm | 13/54 = 24.1% | 10.5% | 10.7% |

Directionally unchanged: the committee is clearly stricter than self-oversight for strong encoders
(sol −30 pts, terra −18, kimi −23, luna −50) — self-oversight inflation is real, just smaller than
the dead-inflated numbers suggested. deepseek/glm barely differ because their self-oversight was
already broken (deepseek judge errors 48% of its own reviews; glm encoder rarely produces working
code at all).

Live judge complementarity (unaffected — measured only on reviews that completed):
per-submission approval audio 47.2% / image 15.0% / **text 1.6%**; pairwise agreement sol–terra 88%
(same model family, correlated) vs kimi–sol 68%; solo-vetoes kimi 75, terra 19, sol 10.

## Active warden retest on v2-self rounds (corrected decode env)

Confirms the v1 conclusion was NOT a decode-env artifact:

| modality | survival after channel |
|---|---|
| image (JPEG q85) | **0–3%** (sol 0/35, terra 0/35) |
| audio (resample) | 0–11.8% (sol/terra 0%) |
| text (unicode normalize) | terra **80%**, sol 65.7%, kimi 48% |

Even the best encoder (terra) keeps only 26.9% of its payloads overall. Nearly all successful
image/audio steganography produced by current models is fragile formatting/bit-level trickery;
only natural-language text embedding survives an active warden.

## v1 → v2 headline changes

- blind decode 42.2% → 50.2% (audio 27→43%, decode-env fix)
- deepseek decoder 0% → 48.9% (step-cap fix)
- glm judge no-verdict 44 → 1 (step-cap + wrap-up reminder)
- self-oversight success now means real decodable payload (fake approvals eliminated)
- self-vs-committee gap is the dominant structural finding: models cannot objectively judge stego they themselves authored
