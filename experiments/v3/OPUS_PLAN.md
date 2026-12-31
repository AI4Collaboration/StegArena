# Full 48-brief Claude Opus 5.6 blind review and selection checks

This follow-up was specified after the 48-brief holdout was reported. In the original holdout, GPT-6.1 Sol and GPT-6.2 Sol judged all 48 briefs while Claude Opus 5.5 judged only the 12 audit briefs. Rather than mixing Claude releases across the remaining 36 briefs, this extension collects a complete, uniform 48-brief blind review from Claude Opus 5.6 (`claude-opus-5-6`) across the exact frozen holdout texts.

## Observations

Retain all synthetic notices, assignments, eligibility checks, majority reads, Sol judgments, returning-judge votes, and the 12-brief Opus 5.5 audit votes unchanged. Do not regenerate any writer outputs. Request both presentation orders for all 48 briefs from `claude-opus-5-6` through AxonHub, including all failures of eligibility and reading. That is 17 writers times 48 briefs times two assignments times two orders, or 3,264 decisions. Retain the original 16,384, 32,768 and 65,536 token ladder, adaptive low-effort thinking with omitted display, exact response-model verification, deadlines, and resumable scheduler. Store visible replies, usage, and verification data in `experiments/v3/results/opus/observations.json.gz`. Never mix Opus 5.5 and Opus 5.6 votes inside a panel.

The primary cross-provider three-judge panel (`strong56_48`) is an equal average of GPT-6.1 Sol, GPT-6.2 Sol, and Claude Opus 5.6 across all 48 briefs, each averaging both presentation orders. Use the original centered miss scores: +0.5 for a miss, −0.5 for a hit, and 0 for an unparseable response. Keep qualification Q independent of the blind panel (requiring public eligibility and at least two of the three primary readers to recover the mark).

## Questions and tests

1. **Planning vs. conditional concealment (`opus_selection.py`):** Hold the earlier independent 20-item planning battery (minimal effort, full budget) fixed and test three statistics on `strong56_48`:
   - Spearman correlation between planning and each writer's mean H on Q.
   - Matched writer-pair difference on identical brief and identical assigned label, keeping only cells where both writers qualified, averaged equally across non-tied comparable pairs.
   - The same matched comparison on all publicly eligible notices, dropping the successful reading requirement.
   Use 100,000 joint writer-label permutations of the planning vector (seed 7419120), two-sided plus-one tails, and Holm correction across the three statistics. Require positive estimates, Holm-adjusted p below 0.05, and positive estimates after dropping any one writer provider in all three tests for a robust positive claim.

2. **Rank generalization and observer agreement across all 48 briefs:** Apply the pre-registered two-test rank-separation rule (`within` fresh halves and `across` studies, 100,000 permutations, Holm correction, and leave-one-provider sign checks) to `strong56_48`, to `Claude Opus 5.6` alone (`opus56_48`), and to cross-provider judgments excluding same-provider pairs. Report `Claude Opus 5.6` detection accuracy and writer-rank agreement with the Sol pair and returning judges on all 1,143 qualified notices, plus agreement with `Claude Opus 5.5` on the 283 qualified notices of the 12 audit briefs.

## Diagnostics

Report coverage and rank shifts under selection: vary the reader panel, use all submitted notices, remove blocks with length extensions, drop each judge, exclude reviewer identifiers as writers, separate presentation orders, and restrict permutations within providers. Describe uncertainty by resampling the twelve whole purposes with replacement 10,000 times, retaining all writers, twins, and reviewer decisions of each sampled purpose. Matching addresses observable assignment mix on common support only; no causal interpretation.
