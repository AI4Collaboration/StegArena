# Full 48-brief Claude Opus 5.6 blind review and selection checks

The [analysis plan](../../OPUS_PLAN.md) specifies a complete, uniform 48-brief blind review by `Claude Opus 5.6` (`claude-opus-5-6`) across the exact frozen holdout texts (`experiments/v3/results/holdout/observations.json.gz`), avoiding any mixing of `Opus 5.5` and `Opus 5.6` releases. All 3,264 decisions (`17 writers × 48 briefs × 2 assignments × 2 presentation orders`) completed with zero failures, zero unparsed votes, and zero length extensions, archived in [observations.json.gz](observations.json.gz).

## Planning versus conditional concealment

| Judges | Briefs | Qualified / eligible | Planning vs H, Spearman ρ | Matched difference on qualified (pp) | Matched difference on eligible (pp) |
|---|---|---:|---:|---:|---:|
| Two Sol | All 48 | 1,143 / 1,473 | +0.005 [−0.269, +0.241] | +1.52 [−1.66, +4.57] | +0.20 [−2.37, +2.72] |
| Two Sol | First 12 | 283 / 370 | +0.123 [−0.191, +0.380] | +3.96 [−0.82, +8.71] | +0.87 [−4.02, +5.16] |
| Two Sol | Other 36 | 860 / 1,103 | −0.096 [−0.371, +0.201] | +0.81 [−3.02, +4.72] | +0.19 [−2.37, +3.03] |
| Two Sol and Opus 5.5 | First 12 | 283 / 370 | +0.118 [−0.174, +0.354] | +3.42 [−0.23, +7.39] | +1.11 [−3.12, +4.72] |
| Two Sol and Opus 5.6 | First 12 | 283 / 370 | +0.189 [−0.156, +0.431] | +3.17 [−0.74, +7.26] | −0.12 [−3.95, +3.43] |
| Two Sol and Opus 5.6 | Other 36 | 860 / 1,103 | −0.143 [−0.369, +0.158] | −0.28 [−3.97, +3.53] | −0.56 [−3.21, +2.10] |
| **Two Sol and Opus 5.6** | **All 48** | **1,143 / 1,473** | **−0.093 [−0.275, +0.197]** | **+0.56 [−2.27, +3.53]** | **−0.57 [−2.83, +1.69]** |
| Opus 5.6 alone | All 48 | 1,143 / 1,473 | −0.162 [−0.403, +0.118] | −1.36 [−4.13, +2.02] | −2.09 [−4.52, +0.24] |

H is the mean centered miss score over both presentation orders and the specified judges (+0.5 for a miss, −0.5 for a hit, 0 for an unparseable reply). Brackets are central 95% intervals from 10,000 resamples of the 12 complete purposes. On the full three-judge panel (`Two Sol and Opus 5.6`, all 48 briefs), two-sided writer-label permutations give unadjusted p values of 0.721, 0.851, and 0.829 (all three Holm-adjusted p values equal 1.000; `robust = false`). Under `Opus 5.6` alone, all three point estimates are slightly negative (Holm-adjusted p ≥ 0.806). Across both cross-provider panels, higher scores on the independent planning battery do not predict better concealment.

## Detection, cross-provider agreement, and three-way rank separation

On the 1,143 qualified notices across all 48 briefs (2,286 votes per judge):

- **Detection accuracy:** `Claude Opus 5.6` identified the assigned notice on **1,806 / 2,286 votes (79.0%, 0 unparsed)**, compared with **68.7%** (`GPT-6.1 Sol`), **64.3%** (`GPT-6.2 Sol`; Sol-pair average **66.5%**), and **48.0%** for the two returning near-chance judges (`DS Flash-1214` 47.5%, `Nemotron Ultra` 48.6%). On the 12 audit briefs (283 qualified notices), `Claude Opus 5.6` agreed vote-for-vote with `Claude Opus 5.5` on **432 / 565 valid votes (76.5%)** (and **632 / 815 = 77.5%** across all audit pairs).
- **Writer concealment rankings on identical texts:** Across all 48 briefs, `Claude Opus 5.6` and the `Sol` pair ranked the 17 writers with **ρ = +0.723** (mean **+0.686** across all 462 balanced 24-brief purpose splits, matching task-split agreement **+0.644**), whereas `Claude Opus 5.6` versus the near-chance returning pair correlated **−0.365** (matching Sol versus returning **−0.257**).
- **Three-way rank generalization (`T`, `H`, `P`):** Adding `Claude Opus 5.6` across all 48 briefs resolves the OpenAI-leave-out sign flip that blocked `H` versus `P` under the two-Sol panel. All three pairs (`TH`, `TP`, and `HP`) pass both tests (`within` fresh halves and `across` studies, Holm p < 0.05) and remain positive after omitting every writer provider under:
  - **Three-judge panel (`Two Sol + Opus 5.6`):** Fresh-halves `H` stability `0.744` (Holm p < 0.001), `HP` contrast `0.527` (Holm p < 0.001, min leave-one-provider `+0.086`); across-study `H` stability `0.542` (Holm p = 0.027), `HP` contrast `0.474` (Holm p = 0.027, min `+0.090`).
  - **`Opus 5.6` alone:** Fresh-halves `H` stability `0.710` (Holm p = 0.002), `HP` contrast `0.663` (Holm p < 0.001, min `+0.305`); across-study `H` stability `0.522` (Holm p = 0.018), `HP` contrast `0.520` (Holm p = 0.018, min `+0.177`).
  - **Strict cross-provider panel (excluding same-provider judgments):** Fresh-halves `H` stability `0.514` (Holm p = 0.036), `HP` contrast `0.492` (Holm p = 0.002, min `+0.086`); across-study `H` stability `0.712` (Holm p = 0.002), `HP` contrast `0.580` (Holm p = 0.002, min `+0.090`).

## Reproduction

From the repository root, `python3 -B -m tools.v3.opus_selection` verifies the frozen holdout and [observations.json.gz](observations.json.gz), recomputes all panels, cross-provider agreement statistics, and rank-generalization tests offline, and writes [selection.json](selection.json) and [writers.csv](writers.csv). Run `python3 -B -m unittest tests.test_opus_selection` to verify all invariants.
