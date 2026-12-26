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

## What can be reconstructed

The evidence analysis reconstructs each reviewer's ranking against its actual controls and each edit's effect from stored scores. It does not resample the sender models or rerun the original decoders. The two AI annotation checks preserve prompts, labels and judgments. Repeated sampling from a hosted model can change outputs even under the same name. Original intermediate U2 texts are missing for seven archived attempts. The complete follow-up drafts are available in `paired_feedback/pilot.json` and `paired_feedback/transfer.json`. The later U2 sessions differ in more than feedback. No comparison establishes a causal effect of feedback or a general ordering of model propensity.

## Figures and manuscript

To regenerate the figures, use a writable copy of the archive. This replaces figure outputs in the local copy.

```bash
python3 -B tools/v3/figures.py experiments/v3/results
```

The separate source archive has `main.tex` at its root. In the complete repository, use `experiments/v3/paper/`. In either case, run `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex` in the folder containing `main.tex`. The manuscript uses anonymous ICML 2027 review mode. Appendix J describes changes made after pilot inspection. The source and review archives contain a bibliography link index. This index checks citation metadata and does not certify all claims made by the cited works.
