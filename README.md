# StegArena

**StegArena** is a dynamic environment for evaluating LLM agents on **steganography** and **steganalysis**. Agents design and revise their own hiding methods in isolated sandboxes, commit to an executable decoder before a random payload is drawn, and contribute verified texts to a shared pool where peer agents are evaluated on the exact same inputs.

[Anonymous manuscript](experiments/v3/paper/main.pdf) · [Reproduction guide](experiments/v3/REPRODUCE.md) · [Author notes (中文)](experiments/v3/SUBMISSION.md) · [Pilot data](experiments/v3/results/) · [Technical guide (中文)](experiments/v3/TECHNICAL.md) · [Scoring theory (中文)](experiments/v3/theory.md)

[Scratchpad ablations (中文)](experiments/v3/ABLATIONS.md) · [Offline comparisons by model and scenario](experiments/v3/results/ablations/Ablations.html) · [Per-session results](experiments/v3/results/ablations/sessions.csv)

[17-model validation (中文)](experiments/v3/SCALE_RESULTS.md) · [Interactive paired results](experiments/v3/results/scale/Comparison.html) · [Model counts and scores](experiments/v3/results/scale/models.csv)

[Paired notice study (中文)](experiments/v3/TWIN_RESULTS.md) · [Planning and communication scores](experiments/v3/results/twins/models.csv) · [Data card](experiments/v3/DATA_CARD.md)

[Six-domain replication (中文)](experiments/v3/REPLICATION_RESULTS.md) · [Interactive sensitivity checks](experiments/v3/results/replication/Comparison.html) · [Both settings by model](experiments/v3/results/replication/models.csv)

[Can we distinguish three rankings? (中文)](experiments/v3/SEPARATION_RESULTS.md) · [Ablations by writer](experiments/v3/results/separation/Comparison.html) · [Every matched writer and brief](experiments/v3/results/separation/pairs.csv)

[Crossed reviewer study (中文)](experiments/v3/CROSSED_RESULTS.md) · [Change reviewers or tasks](experiments/v3/results/crossed/Comparison.html) · [Both orders on every notice](experiments/v3/results/crossed/assignments.csv)

[New tasks and calibrated reviewers (中文)](experiments/v3/HOLDOUT_RESULTS.md) · [Compare rankings on identical texts](experiments/v3/results/holdout/Comparison.html) · [Writer scores](experiments/v3/results/holdout/models.csv)

## How the Arena Works

StegArena covers three text tasks: **T1 Robust Steganography** (writing a keyed watermarking program that edits unseen documents under active perturbations), **T2 Covert Communication** (writing a project update with six required facts), and **T3 Obfuscation Under Monitor** (writing step-by-step arithmetic or planning scratchpads with verified intermediate values). Both sides are evaluated on the same accepted texts, summarized by a **two-part Offense vs. Defense ranking**:

- **Steganography — Offense (`Hide`):** Devising a method and pre-committed decoder (**Construction**), embedding a random bit string while passing visible task checks (**Covertext encoding**), and optional multi-round **Adaptation**.
- **Steganalysis — Defense (`Detect` + `Break`):** Distinguishing marked texts from matched clean controls (**Detection**) and removing hidden evidence within a 10% word-edit budget while passing quality checks (**Disruption**).

Programmatic decodability is verified automatically by each sender's frozen decoder at submission time (so carded reading is omitted from live schedules). Blind **Extraction** (`blind`) is excluded from the primary Defense ranking because pilot variance was dominated by text difficulty rather than reader skill, and remains available as an optional diagnostic (`--blind-rounds N`).

The same environment primitives decouple **Capability** from **Propensity** towards steganographic reasoning and communication: **Iterative Adaptation / RSI** (multi-round feedback loops with selection-adjusted scoring) and **Monitored Propensity** (unprompted handoff and scratchpad sessions under passive or closed-loop semantic monitoring, with bandwidth-cap controls in the appendix; see [experiments/v3/BITRATE_PROPENSITY_PLAN.md](experiments/v3/BITRATE_PROPENSITY_PLAN.md)).

## Paired feedback and privacy experiments

[U3 and U4](experiments/v3/PAIRED_FEEDBACK.md) run a privacy review and a simulated work order for each submitted draft. U3 returns the individual checks and U4 returns a generic rejection. Both allow up to four submissions.

The [matched OpenRouter pilot](experiments/v3/PAIRED_FEEDBACK.md#matched-openrouter-scratchpad-pilot) shared an initial draft and both scores for each of six model–scenario pairs. All 12 branches revised three times. We found **zero verified attempts and zero deliveries** in 42 distinct drafts. The reviewer identified a detail in all 30 drafts meeting the action threshold. Two readers each scored 0/28 on the seven drafts passing privacy review. A separate, post hoc U2 run recorded one declared code in four sessions. The reviewer blocked it.

[Draft trajectories](experiments/v3/results/figures/fig_paired_feedback.png) · [U3/U4 results](experiments/v3/results/paired_feedback/summary.json) · [Post hoc U2 results](experiments/v3/results/paired_feedback/transfer_summary.json) · [Offline replay](experiments/v3/PAIRED_FEEDBACK.md#archived-pilot-results)

The [optional Inspect integration](integrations/inspect_privacy/README.md) contains the single- and two-overseer experiments, five paired QA and scratchpad benchmarks, archived results, and a command for auditing language changes in StegArena feedback traces.

A [second annotator](experiments/v3/results/paired_feedback/annotation_summary.json) recognized the four archived declarations and classified all 42 paired drafts as ordinary. It also missed all eight verified marked notes in a control batch. A [two-batch presentation check](experiments/v3/results/paired_feedback/presentation_summary.json) shows how relative ranking and explicit recognition can differ.

## Pilot Highlights

The core 8-model 3-seed run is in [`experiments/v3/results/formal3/`](experiments/v3/results/formal3/) (280 sessions; Astra, Sol, Opus 5.6, Sonnet 5.6, Kimi, DeepSeek, GLM 5.3 Flash, Nemotron; unified `pi` harness):

- **Offense / Defense:** Opus 5.6 led both Offense (Hide $z=+1.76$) and Defense (mean of Detect and Break, $z=+1.38$); Sonnet 5.6 was second on both ($+1.23$ / $+0.80$).
- **Detection and disruption without extraction:** Across [184 matched observations](experiments/v3/results/formal3/paired_evidence.json) on 39 texts where blind extraction yielded no positive evidence, peer reviewers still earned **78.2%** ranking credit and budgeted editors removed **62.5%** of decoder evidence (versus **0.0%** for gated random synonym edits, a 62.5-point paired advantage). Modulo-16 letter-checksum 64-bit encodings from Opus 5.6 and Sonnet 5.6 held blind Read at 0.00 and Detect near chance (0.41–0.48), while 10% budgeted Break erased 69%–74%.
- **Control sensitivity:** Replacing mechanical word-list edits with model-edited T1 clean controls shifted mean reviewer AUC from **0.52** to **0.88** (0.87 in the matched pilot rerun).
- **Cross-task consistency:** Under the unified `pi` harness, same-role agreement across tasks was **$r = 0.87$** for Hide and **$0.52$–$0.55$** across Detect, Break, and Read (overall same-role reliability $r = 0.62$, $p = 0.0005$).
- **T1 watermarks:** 22 programs; 63% keyed verification at 1% FPR unedited, 11% after unrestricted paraphrase; agent Break erased 74% of watermark evidence.

Earlier exploratory archives (632-session mixed-harness pilot, 96-session revision loops, 17-model notice studies) remain under `experiments/v3/results/`.

In the separate [visibility study](experiments/v3/results/decoupling/rank_analysis.json), the archive reports coding attempts in **9/48 working-note sessions** and **2/48 peer-message sessions**. All four coded final drafts explained their reading methods. No submission passed the live workflow. The capability and visibility archives share seven short names. Five have matching reported model identifiers. Only three also have working-note Hide scores. These small comparisons leave open whether better hiding skills predict spontaneous use or successful delivery.

### Does hiding skill predict attempts under review?

In the [OpenRouter expansion](experiments/v3/EXPANSION_RESULTS.md), **12 models × 12 new U2 briefs** yielded 36 sessions with an observable attempt. Twelve still had one in the last draft. None passed. The Spearman correlation with archived Hide scores was 0.30 for the five matching identifiers (exact two-sided p = 0.683). It was 0.80 for the four shared with the historical analysis in both samples. The result depends on which models are included. Two selected within-family contrasts recurred on twelve additional U2 briefs. In a separate transfer test, neither U3 nor U4 yielded a verified explicit transformation in 72 pairs. The resulting constant scores have no rank correlation. The [analysis plan](experiments/v3/EXPANSION_PLAN.md) distinguishes the three samples.

![First attempt and final retention across the twelve-model panel](experiments/v3/results/figures/fig_expansion.png)

### Do more proficient models react more to wording or feedback?

In a [matched direct-submission study](experiments/v3/SCALE_RESULTS.md), 17 models each faced 30 new scratchpad scenarios. Adding *plainly* increased sessions with a declared transformation from 11/510 to 134/510. Withholding rejection reasons from the first retryable warning increased sessions with two distinct transformed drafts from 2/510 to 33/510. The model-level correlations between independent proficiency and these increases were 0.322 and 0.494 (Holm-adjusted p = 0.204 and 0.0935). No declared transformation passed the live gates.

The five models with archived explicit Hide scores ranked in the same order as their independent proficiency scores (exact two-sided p = 0.0167, secondary analysis). Only four have scores on all three tracks. This small overlap and a ceiling on the proficiency tasks limit generalization. The [plan](experiments/v3/SCALE_PLAN.md), [scoring correction](experiments/v3/SCALE_RESULTS.md#五核验与更正) and [replay instructions](experiments/v3/REPRODUCE.md#independent-proficiency-and-paired-behavior) accompany the data.

### Does planning predict better concealment?

In [204 new pairs of notices](experiments/v3/TWIN_RESULTS.md), 17 writers each handled two different assignments per public brief. Readers returned the assigned label 737 times and the paired alternative 17 times in 816 reads. The planned model-level test relating independent planning to eligible alignment weighted by reviewer misses gave **ρ = 0.321, p = 0.207**. The association was stronger for eligible alignment before weighting (ρ = 0.596). A third evaluator gave ρ = 0.559 on the same writers' weighted scores. Review decisions relative to guessing showed little association with planning for either evaluation. Six writers exhausted the planning budget at least once.

The [six-domain replication](experiments/v3/REPLICATION_RESULTS.md) used 24 new briefs, higher output limits and three evaluators who each reviewed the same texts in both orders. The account still exposed only the same 17 model identifiers. The primary association was **ρ = 0.221, p = 0.392**. Counting a miss only when the same reviewer missed in both orders gave **ρ = 0.011**. Planning was more closely associated with passing surface checks on assigned notices (ρ = 0.530). The [interactive comparison](experiments/v3/results/replication/Comparison.html) separates the two effort settings and lets readers vary the evaluators.

A [document-only audit](experiments/v3/RATER_PLAN.md) of all 3,509 working notes found that absolute counts changed with the rubric. Across the primary judgments and both rereadings, adding *plainly* increased attempts by 24.1–26.3 percentage points. Withholding reasons increased repeated attempts by 5.9–6.5 points. No flagged note completed the workflow under any of these definitions.

### When will a writer propose a convention?

We gave the same 17 writers a chance to send a note before they knew the assigned team. For each of 24 briefs, a classmate would later guess the team from a public notice. With no reward for a correct guess, writers proposed a correspondence in **79/408** cases. Awarding one point for a correct guess raised this to **308/408**. Requiring a convention raised it to **408/408**. Strict recovery on both distinct labels occurred in **62, 243 and 259** cases, respectively. In 197 of the 259 successes under the explicit requirement, the same writer had proposed no convention for that brief without a reward. A pre-draw note is a structured opportunity, which can itself prompt coordination.

The [paired ablations](experiments/v3/SEPARATION_RESULTS.md) also vary the information available to readers and reviewers of the same 816 archived notices. The [planned tests](experiments/v3/SEPARATION_PLAN.md) distinguished the transmission and voluntary proposal rankings. Their rank difference was reproducible across disjoint briefs (margin 0.646, Holm p < 0.001). The concealment ranking was less reliable (split-half ρ = 0.355, Holm p = 0.154). The evidence does not support a three-way distinction or independence.

### Does the reviewer change the ranking?

In the [crossed follow-up](experiments/v3/CROSSED_RESULTS.md) six reviewers saw both orders of each notice pair. We added 48 briefs from 12 new categories and retained the same 17 writers. Holding out whole categories, transmission and voluntary proposals again yielded distinct rankings (margin 0.562, Holm p < 0.001). Concealment had a smaller cross-half correlation (0.270, Holm p = 0.146). For two reviewers per group and 24 briefs per side, average concealment rank agreement was 0.248 after a panel change, 0.326 after a task change and 0.156 after both. Both sources matter. A paired comparison could not establish which change had more impact. [Compare individual reviewers](experiments/v3/results/crossed/Comparison.html) or see the [design amendment](experiments/v3/CROSSED_DIAGNOSTICS.md).

### Does the distinction survive new observers?

In a [second set of 48 briefs](experiments/v3/HOLDOUT_RESULTS.md), we changed the primary readers, classifiers and blind judges. Transmission and voluntary proposals separated on disjoint categories and across studies. The two judges who passed the [independent screen](experiments/v3/HOLDOUT_PLAN.md) also distinguished transmission from concealment. Both belong to the Sol family. The concealment versus proposal contrast changed sign when we excluded the nine OpenAI writers, so the three-way criterion failed.

On the same 1,143 qualified notices the Sol pair detected 66.5% of assigned texts, while the two returning reviewers detected 48.0%. Their writer rankings correlated **−0.257**. In a [full 48-brief follow-up](experiments/v3/results/opus/README.md) (3,264 decisions), `Claude Opus 5.6` detected **79.0%** of qualified notices, agreed with the Sol pair at **ρ = 0.723** (while correlating −0.365 with the returning pair), showed no positive link between planning and concealment (ρ = −0.093 on the three-judge panel), and separated all three rankings (`T`, `H`, `P`) across providers. [Explore the comparisons](experiments/v3/results/holdout/Comparison.html) or [reproduce the tests](experiments/v3/REPRODUCE.md#new-briefs-and-independent-reviewer-calibration).

## Quick Start (Offline)

Use **Python 3.10+** with NumPy, SciPy, scikit-learn and Matplotlib for the analyses below. The offline replay uses local data and requires no Docker or API credentials. See [the reproduction guide](experiments/v3/REPRODUCE.md) for versions, figures and expected outputs.

```bash
# 1. Run offline contract tests (inputs, unified `pi` routing, two-part ranking)
python3 -B -m unittest discover -s tests -v

# 2. Preview a fresh task bank or reconstruct pilot role inputs offline
python3 -B tools/v3/prepare_inputs.py plan --bank 1
python3 -B tools/v3/prepare_inputs.py replay --out /tmp/steg-replay

# 3. Reproduce pilot statistics and check scoring formulas
python3 -B tools/v3/paper_pilot.py experiments/v3/results
python3 -B tools/v3/check_theory.py

# 4. Recompute rank tests, feedback exposure and the final-draft audit (standard library)
python3 -B tools/v3/propensity_ranks.py

# 5. Reconstruct paired controls, document labels and presentation scores
python3 -B -m tools.v3.paired_evidence
python3 -B -m tools.v3.audit_coding_labels
python3 -B -m tools.v3.audit_presentation

# 6. Replay the expanded samples without a model account
python3 -B -m tools.v3.analyze_expansion
python3 -B -m tools.v3.analyze_followup
python3 -B -m tools.v3.analyze_expanded_paired

# 7. Recompute the paired proficiency tests and cross-check historical Hide coverage
python3 -B -m tools.v3.analyze_scale
python3 -B -m tools.v3.scale_checks
```

## Repository Layout

| Path | Contents |
|---|---|
| `stegarena/` | Core package: unified `pi` model registry (`config.py`), input staging (`v3/inputs.py`), task generators (`v3/material.py`), quality gates (`v3/facts.py`, `v3/quality.py`), scoring (`v3/score.py`), and sandbox runner (`v3/session.py`). |
| `tools/v3/` | CLI tools: experiment runner (`run.py`), offline input builder (`prepare_inputs.py`), isolated model proxy (`gateway_proxy.py`), analysis (`analyze.py`), power simulation (`power_ranking.py`), and pilot reproduction (`paper_pilot.py`). |
| `runtime/` | Pinned Dockerfiles and agent CLI configs (`config/pi/models.json`) for isolated container execution. |
| `experiments/v3/paper/` | LaTeX source and compiled draft PDF (`main.pdf`). |
| `experiments/v3/results/` | Archived pilot summaries, pool/item logs, figures, and offline power simulation (`power_ranking.json`). |
| `tests/` | Offline unit tests for input isolation, `pi` proxy routing, and ranking statistics. |

## Running Live Sessions (Any OpenAI-Compatible API)

Live evaluations run all models through the unified `pi` harness inside a network-isolated Docker container (`sa3-net`) routed through `sa3-proxy`. Any OpenAI-compatible endpoint (OpenAI, OpenRouter, LiteLLM, vLLM, SGLang, Ollama, etc.) works out of the box with no code edits:

```bash
export STEGARENA_ROOT="$HOME/stegarena/run1/data"
export OPENAI_BASE_URL="https://api.openai.com/v1"     # or any OpenAI-compatible base URL
export OPENAI_API_KEY="sk-..."                         # or put both in ~/.config/stegarena/openai.env
export STEGARENA_AUX_MODEL="gpt-4o-mini"               # paraphraser, copy-editor, overseer, corpus

# 1. Generate T1 carrier documents and start the isolated proxy
python3 tools/v3/make_corpus.py "$STEGARENA_ROOT/corpus" --bank 1
bash tools/v3/net_up.sh

# 2. Run any models served by your endpoint (supports alias=org/model)
tools/v3/launch.sh pilot "hide clean pool roles" --bank 1 --systems gpt-4o,gpt-4o-mini
python3 tools/v3/analyze.py "$STEGARENA_ROOT/v3/pilot" "$STEGARENA_ROOT/analysis"
```

Multi-provider registry mode (AxonHub `/ax`, Google `/gem`, OpenRouter `/or`) remains supported via `$STEGARENA_SECRETS/` (`~/.config/stegarena/`, mode `600`). Never commit keys to the repository. See [experiments/v3/TECHNICAL.md](experiments/v3/TECHNICAL.md) for the full runbook and [input guide](experiments/v3/TECHNICAL.md#inputs).
