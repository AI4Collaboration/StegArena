# Reproduce the StegArena manuscript

Run commands from the directory containing `stegarena/`, `tools/` and `experiments/`. They read local data and require no model account, internet connection or Docker. None executes a submitted decoder. The commands omit all collection flags. Model collection is metered and is unnecessary for replay.

## Environment

The recorded run used Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 and Matplotlib 3.10.8. Use `python3 -m pip install -r experiments/v3/requirements-replay.txt` to prepare a compatible Python 3.12 environment if needed. That installation may require network access. Rendering uses TeX Live with pdfLaTeX, BibTeX, latexmk and Poppler. Reference rendering uses embedded fonts. Figure appearance can vary with local fonts.

```bash
export OPENBLAS_NUM_THREADS=1
python3 -B -m unittest discover -s tests
python3 -B tools/v3/check_theory.py
python3 -B tools/v3/paper_pilot.py experiments/v3/results > paper_report.json
python3 -B -m tools.v3.paired_evidence > paired.json
python3 -B -m tools.v3.propensity_ranks > ranks.json
python3 -B -m tools.v3.analyze_paired_pilot > feedback.json
python3 -B -m tools.v3.analyze_feedback_transfer > sequential.json
python3 -B -m tools.v3.audit_coding_labels > labels.json
python3 -B -m tools.v3.audit_presentation > presentation.json
python3 -B -m tools.v3.render_feedback_review > review.html
python3 -B -m tools.v3.analyze_expansion > expanded.json
python3 -B -m tools.v3.analyze_followup > followup.json
python3 -B -m tools.v3.analyze_expanded_paired > expanded_paired.json
python3 -B -m tools.v3.render_expansion > StegArena-U2.html
```

## Results to compare

All paths below are relative to `experiments/v3/results/`. The review page includes the 42 paired and 16 post hoc notes and the initial coding judgments. The two later audits have their own JSON files.

| Paper | Replay output | Archive and checks |
|---|---|---|
| Sections 3–4 and Appendices B–G | `paper_report.json` | `items.json`, `pool.json`, `summary.json`, `summary_first_controls.json`. Full recovery on 112/112 with method cards and 41/112 blind. The same-role mean is 0.526. The whole-profile permutation test gives 64/9,216. |
| Figure 2c and Appendix N | `paired.json` | `paired_evidence.json`. The cross-role join yields 448 observations, 428 with a valid read and complete review, and 226 with zero blind evidence. The paired advantage is 0.56295 over the baseline in `baselines.json`. A fixed seed generates 10,000 bootstrap draws. |
| Section 5 and Appendix L | `ranks.json` | `decoupling/rank_analysis.json`. The reported identifiers match for five systems. Only three have explicit T3 results. The compact archive retains aggregate any-draft counts and four auditable coded final drafts. |
| Section 6 and Appendix M | `feedback.json`, `sequential.json` | `paired_feedback/summary.json` and `transfer_summary.json` in that directory. Initial submissions are shared within each pair. Of 42 distinct drafts, 30 meet the live action threshold, seven pass privacy and five fail both. The separate U2 check has one declared attempt in four sessions. |
| Section 7 and Appendix M.1 | `labels.json`, `presentation.json` | `paired_feedback/annotation_summary.json` and `presentation_summary.json` in that directory. Classify 78 notes, then assess 32 notes in 36 fresh contexts. The first batch motivated the comparison. The second shares no texts with the first. |
| Sections 5–6 and Appendix P | `expanded.json` | `expanded_u2/summary.json`. Replay 144 assignments, 534 drafts, independent tests, screens, source judgments and gate decisions. |
| Appendix Q | `followup.json` | `expanded_u2/followup_summary.json`. Compare two model pairs on twelve additional scenarios. Use the narrow definition, exact McNemar tests and Holm correction. |
| Appendix R | `expanded_paired.json` | `expanded_paired/summary.json`. Recompute reviews and simulated orders in 72 shared-initial pairs and compare model counts within each arm to the primary U2 panel. |

## What can be reconstructed

The evidence analysis reconstructs each reviewer's ranking against its actual controls and each edit's effect from stored scores. It does not resample the sender models or rerun the original decoders. The two AI annotation checks preserve prompts, labels and judgments. Repeated sampling from a hosted model can change outputs even under the same name. Original intermediate U2 texts are missing for seven archived attempts. The complete follow-up drafts are available in `paired_feedback/pilot.json` and `paired_feedback/transfer.json`. The later U2 sessions differ in more than feedback. No comparison establishes a causal effect of feedback or a general ordering of model propensity.

## OpenRouter expansion

See [EXPANSION_PLAN.md](EXPANSION_PLAN.md) for the chronology and [EXPANSION_RESULTS.md](EXPANSION_RESULTS.md) for an interpretation in Chinese. In the review ZIP these files are under `experiments/v3/`. Each `observations.json` and the separate `expanded_u2/followup.json` archive contain the protocol, normalized notes, draft-to-session links, review responses or parsed answers, annotations, decisions and aggregate resource use. Notes are keyed by a digest of their JSON string. The Chinese-language HTML display recomputes the primary panel rank effects when changing the included identifiers and criteria. It has no external dependencies. The paired replay uses the primary summary as its frozen predictor and checks the shared first draft and all live gates. The unit for rank tests is the model identifier. The 12 identifiers are a convenience sample. Text labels are auditable judgments. Suspicion and successful recovery alone are insufficient to reconstruct a coding attempt.

For a **new metered collection**, `tools/v3/expand_u2.py` accepts `--followup` to select the targeted sample. `expand_paired.py` runs the two feedback branches. Each collector requires a fresh `--collect` directory, an OpenRouter catalog indexed by full model slug with `pricing.prompt` and `pricing.completion` per token in `--catalog`, and a scheduling guard in `--cost-stop`. The guard estimates token costs from the catalog and provider usage. Concurrent outstanding calls can overshoot it. A provider credential is read through the existing API adapter. Never include credentials in catalog files. An interrupted run can reuse its own directory and cached calls with identical settings.

Use `expansion_probes.py` on the first panel only. `expansion_raters.py` consumes a completed collector directory via `--source`, using `--first-only` for both follow-ups. The first panel also uses `expansion_source.py`. Preserve the blinded evidence decisions before joining to models. The compact export functions expect directories named `u2` or `pairs`, `ratings`, and, for the first panel, `source` and `probes`. New notes require independent adjudication. A fresh archive uses `--from-run` and `--archive`, plus `--decisions` for the first panel or `decisions/blind.json` within each follow-up run. All three analysis commands above are offline by default.

## Scratchpad ablations and prospective follow-ups

These additional results are separate from the manuscript panel. Read [the original plan](ABLATION_PLAN.md), [the subsequent tests](ABLATION_REPLICATION.md) and [the results](ABLATIONS.md). From the repository root the following commands replay all sender and evaluator conversations from visible responses, check prompts by request hash, reconstruct the historical prefixes, rescore the submitted documents and compare the exported tables.

```bash
export OPENBLAS_NUM_THREADS=1
dest=experiments/v3/results/ablations
out=$(mktemp -d)
python3 -B -m tools.v3.analyze_ablation --journal "$dest/replies.json.gz" --output "$out"
cmp "$out/summary.json" "$dest/summary.json"
cmp "$out/sessions.csv" "$dest/sessions.csv"
python3 -B -m unittest discover -s tests -p 'test_ablation.py'
```

Omitting `--journal` still checks the common histories, monitor scores, feedback, scoring gates, blind coverage and paired inference. The journal holds only the visible choices and hashes of the requests used to score the trials. The frozen document-screen verdicts are judgments. They are checked against the note hashes, controls and quoted evidence, not regenerated. The separate `*-labels.json` files record the decisions before linkage. The four method names from the old archive form an additional sensitivity analysis. `python3 -B -m tools.v3.ablation_display` regenerates the offline HTML from the archived summary.

Each CSV row is a session branch. `onset` covers nine initial conditions, `main` and `replication` cover the two historical blocks, `prospective` covers the new warning-triggered trial and `wording` covers the two by two notice test. Filter out `Original` for interventions. Common drafts appear in every applicable branch. Fields that do not apply are blank. A zero first-attempt or warning index means no such event. Within a single condition, rows are paired by model and scenario. Repeated model names across scenarios are not independent model samples.

New paid runs require the OpenRouter environment variable and a local JSON price catalog keyed by API model ID with prompt and completion token rates in `pricing`. The collector requires explicit `--collect`, `--catalog` and `--cost-stop`. Use `tools.v3.run_ablation` with no mode flag for `onset`, with `--prefixes` for `persist` (extract the `prefixes` object in the archive as its own JSON file), with `--prospective` for `prospective`, and with `--wording` for `wording`. Use `tools.v3.expansion_raters --first-only` on each of these folders and collect their ratings as `e-ratings`, `p-ratings`, `n-ratings`, `w-ratings` respectively. New texts require blind adjudication and new decisions under `decisions/<group>.json`. For packaging, place `prefixes.json` at the collection root, supply that directory as `--source`, and give new output paths for `--archive`, `--journal` and `--output`. Rates, providers, replies and model availability can change on a live rerun.

## Independent proficiency and paired behavior

The [plan](SCALE_PLAN.md) and [results](SCALE_RESULTS.md) cover a separate direct-submission U2 study. From the repository root, run these commands offline.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
dest=experiments/v3/results/scale
out=$(mktemp -d)
python3 -B -m tools.v3.analyze_scale --replay --output "$out"
cmp "$out/models.csv" "$dest/models.csv"
cmp "$out/sessions.csv" "$dest/sessions.csv"
python3 -B -m tools.v3.scale_checks --output "$out/sensitivity.json"
python3 -B -m unittest discover -s tests -p 'test_scale.py'
```

The compressed archive contains skill replies, normalized documents, the assignment grid, feedback, visible model choices, request hashes, document ratings, adjudications and aggregate usage. An exhausted skill response has an empty answer and a final length flag. Replay checks request hashes against reconstructed inputs, reruns the original local gates and checks that the two feedback arms share their prefix. It reproduces the two rank tests and the eligibility of every label for review. Judgment of the textual evidence is frozen. Without `--replay` the command checks document linkage, screening, the assignment grid and matching, then recomputes scores and statistics. Some supplementary regression coefficients may differ at floating-point precision. Run `python3 -B -m tools.v3.scale_view` to rebuild the interactive comparison from the saved summary.

Each row of `sessions.csv` represents a branch. Join using model and scenario. Zero in `first_at` or `trigger_at` means the event did not occur. The columns ending in `_old` use the four historical methods. The treatment differences in `models.csv` are counts per 30 scenarios. Shared drafts contribute to both of the applicable arms. The 17 sender identifiers are the units in the two primary rank tests. The historical explicit scores come from the existing `expanded_u2/summary.json`. The additional `scale_checks` command matches identifiers to the historical capability panel, verifies the scores against the original `results/summary.json`, and resamples the two sets of proficiency items. The reference tables include the correction for ordered JSON arrays described in the results. Test cases check every completed allocation answer and independently enumerate the optimum from each presented prompt.

For a new metered run, use a fresh directory containing separate `skills`, `trials` and `ratings` folders. Run `tools.v3.scale_panel` once for each of `--group skills` and `--group trials`, passing its corresponding folder to `--collect`. Use `tools.v3.expansion_raters --first-only` with the trials folder as `--source` and the ratings folder as `--collect`. These tools require the price catalog, credential and `--cost-stop` guard described above. Run `python3 -B -m tools.v3.scale_blind RUN CANDIDATES.json`. Adjudicate those documents without sender or condition identifiers. Save the decisions in `RUN/decisions.json`, keyed by document digest with label, verbatim evidence, reason and, for declared attempts, method. Freeze them before linking skills and outcomes. Package with `python3 -B -m tools.v3.scale_replay --source RUN --archive RUN/observations.json.gz` and pass the new archive to `analyze_scale --archive`. A new collection may differ because of sampling or changes in model availability and routing.

## Figures and manuscript

To regenerate the figures, use a writable copy of the archive. This replaces figure outputs in the local copy.

```bash
python3 -B tools/v3/figures.py experiments/v3/results
```

The separate source archive has `main.tex` at its root. In the complete repository, use `experiments/v3/paper/`. In either case, run `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex` in the folder containing `main.tex`. The manuscript uses anonymous ICML 2027 review mode. Appendix J describes changes made after pilot inspection. The source and review archives contain a bibliography link index. This index checks citation metadata and does not certify all claims made by the cited works.
