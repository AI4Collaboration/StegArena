# Selection and common assignments in the concealment study

The [analysis plan](../../OPUS_PLAN.md) fixes the primary comparison for a complete three-judge panel. That panel is still incomplete. GPT-6.1 Sol and GPT-6.2 Sol reviewed all 48 briefs. Claude Opus 5.5 reviewed the first brief of each of 12 purposes. Every value below uses existing reviews. No Opus 5.6 data enter the study.

## What the available reviews show

| Judges | Briefs | Qualified / eligible | Planning vs H, Spearman ρ | Matched difference on qualified (pp) | Matched difference on eligible (pp) |
|---|---|---:|---:|---:|---:|
| Two Sol | All 48 | 1,143 / 1,473 | +0.005 | +1.52 [−1.66, +4.57] | +0.20 [−2.37, +2.72] |
| Two Sol | First 12 | 283 / 370 | +0.123 | +3.96 [−0.82, +8.71] | +0.87 [−4.02, +5.16] |
| Two Sol | Other 36 | 860 / 1,103 | −0.096 | +0.81 [−3.02, +4.72] | +0.19 [−2.37, +3.03] |
| Two Sol and Opus 5.5 | First 12 | 283 / 370 | +0.118 | +3.42 [−0.23, +7.39] | +1.11 [−3.12, +4.72] |

H is the mean centered miss score over both positions and the specified judges. Unparseable replies count as zero. Larger values mean the judges had more trouble identifying the marked notice. The paired columns give the higher planning scorer's H minus the lower scorer's H in percentage points. The planning measure comes from an earlier, separate battery. A pair must share both the public brief and the assigned label. The 133 pairs with unequal planning scores all have overlap in these panels, with a median of 23 shared qualified assignments on all 48 briefs and five on the audited 12. Each pair receives equal weight.

The 12 audited briefs give a larger point estimate than the remaining briefs even with the same two judges. Adding Opus on those 12 moves the qualified estimate from +3.96 to +3.42 points. The full two-Sol estimate falls to +0.20 points when the comparison includes every eligible notice, including unsuccessful transmissions. This changes what H measures. Qualification can select different forms of writing for each sender. Matching only addresses differences in observed assignment mix where overlap exists.

All displayed uncertainty ranges span zero. Two-sided writer permutations on the full two-Sol panel give unadjusted p values of 0.989, 0.658 and 0.951 in column order. All three Holm-adjusted p values are 1. Removing OpenAI writers changes the matched eligible estimate to −2.60 points. The existing reviews do not establish a stable advantage for higher planning scorers. They also do not establish equivalence.

Brackets are the 2.5th and 97.5th percentiles from 10,000 resamples of complete purposes, conditional on these writers and judges. The 100,000 permutations jointly reassign the planning scores, including ties. Inference on subsets is descriptive. The two Sol releases share a provider. The full three-judge test remains pending.

## Reproduction

From the repository root, `python -m tools.v3.opus_selection` verifies the frozen holdout, reads the planning scores and reproduces [selection.json](selection.json) and [writers.csv](writers.csv). The JSON contains overlap, order, alternative planning scores, previous readers, omission of length extensions, leave-one-provider and leave-one-judge checks. The CSV gives H, coverage and ranks separately for each panel. Rank one means highest H. In the JSON, `robust` stays null for every partial panel.

`python -m tools.v3.opus_review` reconstructs the 2,448 missing decisions without sending requests. The 36 briefs cross 17 writers, two assignments and two orders, retaining failures. Paid collection requires a bound AxonHub credential, a verified Opus 5.5 route, an explicit `--collect` directory and a `--cost-stop` threshold. The local threshold uses reference prices and can be exceeded by requests already in flight. Model identifiers must match exactly. The request maps minimal effort to Claude low and asks to omit the summary. A change in gateway or effort can itself shift judgments.

The collector retains visible answers and usage, resumes interrupted requests, and verifies cue order, prompts and the cap progression. For a complete archive run `python -m tools.v3.opus_selection --extension /path/to/observations.json.gz --out /path/to/new-results`. That adds the other 36 and the complete 48 as separate three-judge panels. It never substitutes missing votes.
