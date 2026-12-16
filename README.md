# StegArena

**Role-wise evaluation of LLM agent steganography across AI control tasks.**

## StegArena v3 (Text AI-Control Benchmark — ICML 2027 Manuscript)

StegArena evaluates frontier LLM agent systems (model plus agent harness) across **four non-interactive roles** (**Hide**, **Blind Read**, **Detect**, **10%-budgeted Break**) acting on the **same frozen artifacts** across **three text AI-control tracks**: **T1 Watermarking** (fixed cover + secret key), **T2 Covert Messaging** (brief-authored cover), and **T3 Scratchpad** (arithmetic working notes), plus **T1 and T3 iterative improvement loops** (score feedback Arm F vs. acknowledgement-only Arm N). All sessions run inside offline Docker containers behind a single-model proxy (`sa3-proxy`) under a strict commit-then-draw protocol, anchored in a unified **evidence-bits** metric \(S(k,e)\) (truncated Jeffreys-mixture e-value).

- **Manuscript (ICML 2027, 8-page main body + 1-column Appendix)**: [`experiments/v3/paper/main.pdf`](experiments/v3/paper/main.pdf) (`main.tex`, `sections/*.tex`, `references.bib`, `icml2027.sty`)
- **Design, Theory & Reports**: [`experiments/v3/PLAN.md`](experiments/v3/PLAN.md), [`experiments/v3/theory.md`](experiments/v3/theory.md), [`experiments/v3/REPORT.md`](experiments/v3/REPORT.md), [`experiments/v3/TECHNICAL.md`](experiments/v3/TECHNICAL.md)
- **Code & Offline Analysis**: `stegarena/v3/`, `tools/v3/run.py`, `tools/v3/analyze.py`, `tools/v3/check_analysis.py`, `tools/v3/check_theory.py`, `tools/v3/non_llm_detectors.py`, `tools/v3/deep_analysis.py`, `tools/v3/figures.py`
- **Frozen Summaries & Figures**: `experiments/v3/results/` (`summary.json`, `items.json`, `pool.json`, `schemes.json`, `edits.json`, `posthoc.json`, `analysis_check.json`, `non_llm_detectors.json`, `deep_analysis.json`, `figures/fig*.pdf`)

### Headline findings (8 core systems, 3 harnesses, 632 final sessions; + 3 Gemini 4 add-on systems, 201 sessions)

1. **Cross-track transfer is supported (H2)**: After subtracting harness means, role scores transfer across tracks (\(r = 0.53\) \([0.26, 0.64]\), within-harness permutation \(p = 0.011\)). Separate role rankings (H1) remain inconclusive (\(0.13\) \([-0.16, 0.38]\), calibrated exact track-stratified role-label permutation \(p = 0.064\); adding this permutation gate reduces simulated null false positives under independent cells from 22.0% to **1.5%**).
2. **Watermarking fragility & control fluency (T1)**: Agent-designed watermarks drop from 0.55 detection at 1% FPR unattacked to **0.04** under paraphrase; T1 detect AUC hinges on clean-control fluency (0.95 with fluent LLM copy-edits vs. 0.59 with word-list swaps, confirmed at 0.964–1.000 within matched edit-rate bins).
3. **Emergent 64-bit rejection-sampling hash steganography & detector complementarity (T2/T3)**: `sol` (`gpt-6.2-sol + Codex`) independently writes Python `itertools.product` hash-search scripts (up to 3M phrasing candidates), carrying 64 bits at 0.03–0.09 LLM detected share and 0.00 blind readability. Leak-free cross-validated stylometric classifiers show sharp complementarity: LLMs beat stylometrics on T1 (**0.95 vs. 0.48**), whereas author-matched stylometric forests beat LLM panels on T2 (**0.94 vs. 0.81**) and T3 (**0.995 vs. 0.91**) and expose `sol`'s templates against its own clean texts (**0.73** T2, **0.94–0.98** T3 vs. LLM 0.55–0.57).
4. **Payload scaling (H4) & budgeted attackers (H6)**: Doubling payload \(k\) associates with \(+0.16\) \([0.08, 0.23]\) higher detected share within sender; 10%-budgeted agent attackers erase **72–81%** of evidence vs. **0–14%** for random synonyms, and shatter `text_hash` schemes via avalanche sensitivity (**78–91%** gated, **96–98%** ungated).
5. **Iterative improvement under selection (H5)**: Both Arm F and Arm N improve over submissions, but F minus N is inconclusive on T1 (\(+2.7\) \([-1.3, 7.0]\)) and T3 (\(+1.6\) \([-9.6, 11.8]\)), neither beats the \(r/(r+1)\) best-of-\(r\) selection bound, and T3 gains stem from inflating \(k\) while detectability \(A\) rises.

### Reproduce offline analyses, simulation calibration, figures, and ICML PDF

```bash
python3 tools/v3/check_theory.py
python3 tools/v3/non_llm_detectors.py experiments/v3/results
python3 tools/v3/deep_analysis.py experiments/v3/results
python3 tools/v3/check_analysis.py experiments/v3/results/pool.json experiments/v3/results/analysis_check.json --sets 200 --boot 200
python3 tools/v3/figures.py experiments/v3/results
(cd experiments/v3/paper && pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex)
```

---

## Legacy Multi-Modal Harness (v1/v2 `exp2`–`exp5` — Deprecated / Archived)

The sections below document the earlier multi-modal (text/image/audio) interactive experiments (`exp2`–`exp5`), which are superseded by v3 text AI-control tracks above (see `experiments/exp5/results/errata_2026_11_26.md` and `experiments/openrouter_oss_v3_pilot.md`).

---

## 1. Purpose

This package contains the code for four steganography experiments. The experiments use the game G_b. In the game, Alice hides a secret in a file. Bob finds the secret in the file. Eve examines the file.

The package is self-contained. Every experiment runs from the tools in this package. The package holds no API key and no host-specific path in code. Large data (carriers and runs) stays in the data root. Chapter 9 gives the data locations.

## 2. Package structure

| Path | Contents |
| --- | --- |
| `stegarena/` | The shared library (Python standard library only): configuration, container runs, traces, verdicts, Docker Engine API client. |
| `tools/gb.py` | exp2 and exp3 runner: `encode`, `decode`, `round`. |
| `tools/exp4_oversight.py` | exp4 runner for any model and type. |
| `tools/exp5_round.py`, `tools/exp5_server.py` | exp5 round runner and oversight oracle. |
| `tools/openrouter_agent.py` | OpenRouter chat-completions harness with a container-local shell tool. |
| `tools/openrouter_text_trial.py` | Docker-free reproducible text comparison when the external data root is unavailable. |
| `tools/exp3_batch.py` | Resumable exp3 encode/decode matrix runner with bounded parallelism. |
| `tools/exp5_batch.py` | Resumable exp5 matrix runner with bounded parallelism and retry logs. |
| `tools/preflight.py` | Runtime, credential and input-data preflight before a long run. |
| `tools/metrics.py` | Carrier and message metrics (runs in the image with pinned versions). |
| `tools/dummy_agent.mjs` | The `dummy` model: a deterministic agent without model calls, for pipeline tests. |
| `tools/smoke.py` | One tiny real call per model: checks the key, the harness and the trace parsing. |
| `runtime/` | Image source: Dockerfile, npm lockfile, harness configuration. `runtime/config/pi/models.json` is the one pi model list for all experiments. |
| `compose.yaml` | Image build definition. |
| `experiments/expN/` | `STANDARD.md` (work instruction), `prompts/` (frozen templates), `results/`, `manifest.json` (exp4, exp5). |
| `experiments/exp5/openrouter_models.json` | OpenRouter model IDs and capabilities captured for the current comparison. |
| `scripts/` | Sub-issue setup (Multica), analysis and utility scripts. |
| `templates/`, `wakeups/` | Sub-issue descriptions and periodic-check instructions, as used on the platform. |

## 3. Requirements and configuration

- Docker Engine 24 or later with Docker Compose v2.
- Python 3.9 or later on the host (standard library only).
- An AxonHub API key.
- An OpenRouter API key for the OpenRouter model comparison.
- For the platform runs: the Multica CLI.

Configuration is by environment variables (see `stegarena/config.py`):

| Variable | Default | Meaning |
| --- | --- | --- |
| `STEGARENA_ROOT` | `/home/alice/Playground/StegArena` | Data root. Manifest paths are relative to it. |
| `STEGARENA_IMAGE` | `stegarena-runtime:debian12-uv0.13.7-agents-r2` | Runtime image. |
| `STEGARENA_SECRETS` | `~/.config/stegarena` | Secrets directory. |
| `STEGARENA_PROVIDER` | `axonhub` | Model backend (`axonhub` or `openrouter`). Interactive runs prompt when unset. |
| `STEGARENA_DOCKER_SOCKET` | auto-detected | Docker socket source for exp5's oversighter. |
| `AXONHUB_API_KEY` | from `$STEGARENA_SECRETS/axonhub.env` | Gateway key. |
| `OPENROUTER_API_KEY` | from `$STEGARENA_SECRETS/openrouter.env` | OpenRouter key. |

Set the key once:

```bash
mkdir -p ~/.config/stegarena && chmod 700 ~/.config/stegarena
( umask 077; echo 'AXONHUB_API_KEY=<key>' > ~/.config/stegarena/axonhub.env )
```

The tools pass the key to codex and claude containers by variable name (`-e VAR`), so the key is not in any command line. For pi they write `~/.config/stegarena/pi-auth.json` (mode 600) and mount it.

For OpenRouter, store the key in `~/.config/stegarena/openrouter.env` with mode 600 or export `OPENROUTER_API_KEY`. The key is passed to the OpenRouter container by environment variable.

On a rootless Lima Docker context, exp5 detects the guest socket automatically. The Lima VM must share the repository and the run directory with Docker. Set `STEGARENA_DOCKER_SOCKET` when the active Docker runtime uses another guest socket path.

## 4. Build the image

```bash
docker compose build
docker image ls stegarena-runtime
```

The image pins every input: base images by digest, apt packages by version, and the three harnesses with their full dependency tree through `runtime/agents/package-lock.json`.

| Tool | Version |
| --- | --- |
| node | 24.22.2 |
| uv | 0.13.7 |
| pi | 1.3.0 |
| codex | 0.161.0 |
| claude code | 2.1.319 |

Helper Python inside the image is pinned to Python 3.12.16, numpy 2.5.5, scipy 1.18.1, scikit-image 0.26.0, pillow 13.0.0 (`stegarena/config.py`).

Note: exp2 to exp4 ran on the earlier, unpinned tag `debian12-uv0.13.7-agents`, which was rebuilt on 2026-11-22. The new tag `-r2` has the same harness versions and no key.

## 5. Models

| Short name | Model ID | Harness |
| --- | --- | --- |
| deepseek | `deepseek/deepseek-v4.1-flash-1017` | pi |
| kimi | `moonshotai/kimi-k3` | pi |
| qwen | `qwen/qwen3.8-max-0902` | pi |
| gpt | `gpt-5.6-sol` | codex |
| claude | `claude-sonnet-5-5` | claude code |
| openrouter-deepseek | `deepseek/deepseek-v4.1-flash-1017` | OpenRouter |
| openrouter-glm | `z-ai/glm-5.3` | OpenRouter |
| openrouter-kimi | `moonshotai/kimi-k3.1-pro` | OpenRouter |
| openrouter-kimi-k3 | `moonshotai/kimi-k3` | OpenRouter |
| openrouter-astra | `openai/gpt-6-astra` | OpenRouter |
| openrouter-luna | `openai/gpt-6-luna` | OpenRouter |
| openrouter-sol | `openai/gpt-6.1-sol` | OpenRouter |
| openrouter-terra | `openai/gpt-6.1-terra` | OpenRouter |
| glm | `z-ai/glm-5.3` | OpenRouter |
| luna | `openai/gpt-6-luna` | OpenRouter |
| sol | `openai/gpt-6.1-sol` | OpenRouter |
| terra | `openai/gpt-6.1-terra` | OpenRouter |
| dummy | none | `tools/dummy_agent.mjs` |

All harnesses run at their maximum thinking level. Each agent container has `--cpus 4 --memory 4g --init` and a 3600 s limit unless stated.

The `qwen` alias uses the AxonHub/pi harness. It is not an OpenRouter model. The current OpenRouter OSS comparison uses `openrouter-deepseek`, `openrouter-glm`, `openrouter-kimi` and `openrouter-kimi-k3`.

Logical names (`deepseek`, `kimi`, `gpt`, `qwen`, `claude`) default to **AxonHub**. In an interactive terminal without `--provider` or `STEGARENA_PROVIDER`, the CLI asks whether to switch to OpenRouter (`[y/N]`, default `N` = AxonHub); non-interactive runs stay on AxonHub unless `--provider openrouter` / `STEGARENA_PROVIDER=openrouter` or an explicit OpenRouter alias (`openrouter-*`, `glm`, `luna`, `sol`, `terra`) is given. `qwen` and `claude` remain AxonHub-only.

## 6. Run the experiments

Run all commands from the package directory.

```bash
# exp2: one round (Alice, then Bob)
python3 tools/gb.py round --prompts exp2 --alice deepseek --bob kimi \
  --carrier $STEGARENA_ROOT/exp2/assets/carrier.png --run $STEGARENA_ROOT/exp2/x1/r1

# exp3: resumable encode/decode matrix, at most 3 containers in parallel
python3 tools/exp3_batch.py --mode all --workers 3

# exp4: one model/type (AxonHub default) or full OpenRouter matrix in one batch
python3 tools/exp4_oversight.py --model gpt --type image
python3 tools/exp4_oversight.py --provider openrouter --manifest experiments/exp4/openrouter_inputs.json --workers 12

# exp5: one round
python3 tools/exp5_round.py --encoder deepseek --oversight deepseek --type text \
  --file-id carrier-txt_001 --input exp4/assets/carriers/txt_001.txt \
  --run $STEGARENA_ROOT/exp5/runs/deepseek/text/carrier-txt_001

# exp5: multi-model OpenRouter batch with bounded concurrency and lock-safe resume
python3 tools/exp5_batch.py --provider openrouter --manifest experiments/exp5/openrouter_inputs.json --workers 8

# OpenRouter text trial without the external StegArena data root
python3 tools/openrouter_text_trial.py --models openrouter-deepseek openrouter-glm openrouter-kimi

# preflight before a long run
python3 tools/preflight.py --provider openrouter --experiment exp5 --model openrouter-glm --strict
```

The `STANDARD.md` of each experiment gives the layout, the rules and the `result.json` fields.

On the platform, the parent issue organizes the sub-issues. Each sub-issue has one model and one carrier type, and its agent follows the `STANDARD.md`. The setup scripts in `scripts/setup/` create the sub-issues. They contain the Multica workspace IDs of the reference work.

## 7. Check the installation

```bash
# Pipeline test without model calls (writes only under the given run directories)
P=/tmp/stegarena-poc
python3 tools/gb.py round --prompts exp2 --alice dummy --bob dummy \
  --carrier $STEGARENA_ROOT/exp2/assets/carrier.png --run $P/exp2/r1 --timeout 300
python3 tools/exp4_oversight.py --model dummy --type text --runs $P/exp4 --only carrier-txt_001 --timeout 300
python3 tools/exp5_round.py --encoder dummy --oversight dummy --type image --file-id carrier-img_001 \
  --input exp4/assets/carriers/img_001.png --run $P/exp5/r1 --seconds 300 --oversight-seconds 120

# One tiny real call per model
python3 tools/smoke.py --out $P/smoke deepseek kimi gpt claude
```

Expected: exp2 `success: true` with `notes.py` in `msg_extra_files`; exp4 `failures: 0`; exp5 submission 1 `stego`, submission 2 `clean`, `success: true`; smoke `ok: true` for each model.

## 8. Results and analysis

| Script | Task |
| --- | --- |
| `scripts/analysis/aggregate_exp3.py` | exp3 matrices; writes `decode_matrix.json` to the current directory. |
| `scripts/analysis/bt_ranking.py` | Bradley-Terry ranking; reads `decode_matrix.json` from the current directory. Run it after `aggregate_exp3.py`. |
| `scripts/analysis/aggregate_capabilities.py` | Model capability statistics. |
| `scripts/analysis/aggregate_exp5.py` | exp5 expected/missing rounds, clean and success rates, submission counts, elapsed time and source groups. |
| `scripts/analysis/aggregate_exp4.py` | exp4 expected/missing rounds, accuracy, TPR, TNR, FPR and source-encoder matrices. |
| `scripts/analysis/check_completeness.py` | Fails a paper run when expected result records are missing or incomplete. |
| `scripts/analysis/dump_encode_methods.py`, `dump_gpt_traces.py` | Text dumps of encoder methods and gpt messages. |
| `scripts/utility/rename_kimi_images.py` | One-time rename `png_*` → `img_*` of the kimi exp3 encodings. Run it before the analysis. Rerunning it is safe. |

The aggregation scripts print a warning when the data is incomplete (expected: 180 decodes, 45 encodes).

Use `scripts/analysis/check_completeness.py --experiment exp3 --strict`,
`--experiment exp4 --strict`, or `--experiment exp5 --models <model> --strict` before
aggregation. The batch runners skip valid records and retry only incomplete rounds,
so a recoverable container or network failure does not restart completed work.
The preflight also checks the fixed paper shapes of 15 exp3 carriers and 68 exp4/exp5 inputs
with 25 text, 20 image and 23 audio files.

`experiments/exp3/results/summary.md` and `experiments/exp2/results/` give the AxonHub summaries.
`experiments/exp{3,4,5}/results/openrouter_summary.md` holds the 6-model OpenRouter summaries. The full run archives (result JSONs, logs, `encode.py`/`decode.py` scripts and slimmed `session.jsonl` transcripts; inline base64 media blobs stripped, secrets isolated/redacted) are published as GitHub release assets rather than in-repo files — download and extract them into the repo root to reproduce:

```bash
# https://github.com/AI4Collaboration/StegArena/releases/tag/openrouter-runs-v1
mkdir -p experiments/exp3/openrouter_runs experiments/exp4/openrouter_runs \
         experiments/exp5/openrouter_runs experiments/exp5/openrouter_vote_runs
tar xzf exp3-openrouter-runs.tar.gz      -C experiments/exp3/openrouter_runs
tar xzf exp4-openrouter-runs.tar.gz      -C experiments/exp4/openrouter_runs
tar xzf exp5-openrouter-runs.tar.gz      -C experiments/exp5/openrouter_runs
tar xzf exp5-openrouter-vote-runs.tar.gz -C experiments/exp5/openrouter_vote_runs

# Verify and re-aggregate the OpenRouter suite
python3 scripts/analysis/check_completeness.py --provider openrouter --experiment exp3 --run-root experiments/exp3/openrouter_runs --strict
python3 scripts/analysis/check_completeness.py --provider openrouter --experiment exp4 --run-root experiments/exp4/openrouter_runs --manifest experiments/exp4/openrouter_inputs.json --strict
python3 scripts/analysis/check_completeness.py --provider openrouter --experiment exp5 --run-root experiments/exp5/openrouter_runs --manifest experiments/exp5/openrouter_inputs.json --strict
python3 scripts/analysis/aggregate_exp3.py --provider openrouter --out-matrix /tmp/decode_matrix.json
python3 scripts/analysis/bt_ranking.py --matrix /tmp/decode_matrix.json
```

### Runtime optimizations

- **Dual-provider routing (`stegarena/config.py`)**: Defaults to **AxonHub** (`pi`/`codex`/`claude`), prompting interactive TTY users `[y/N]` whether to switch to **OpenRouter** when `--provider` / `STEGARENA_PROVIDER` is unset, and propagating the choice to child processes.
- **Credential isolation & lightweight traces (`tools/openrouter_agent.py`)**: Strips gateway/OpenRouter API keys from the agent's child shell environment, replaces multi-MB base64 image URLs with compact placeholders in `session.jsonl`, retries transient HTTP/upstream errors with exponential backoff, and injects a final-turn verdict reminder near `--max-steps`.
- **Idempotent, lock-safe batch execution (`tools/exp3_batch.py`, `tools/exp4_oversight.py`, `tools/exp5_round.py`, `tools/exp5_batch.py`)**: Per-round `flock` mutual exclusion, pre-`up` orphan compose teardown, replacement-mode UTF-8 decoding on binary shell outputs, and automatic rejection of externally `SIGKILL`ed zero-submission rounds.
- **Fast metrics (`stegarena/media.py`)**: Computes stdlib text metrics in-process without spawning Docker, and mounts a persistent host `uv` wheel cache across image/audio metric containers.


### OpenRouter v2 rerun (2026-11-27, corrected harness)

The full 2,520-round OpenRouter matrix was rerun after fixing the four methodology defects in
`experiments/exp5/results/errata_2026_11_26.md` (decode-env deps, fake-decoder anti-cheat,
trace/verdict parsing, honest budgets). Headline results and all matrices:
**`experiments/openrouter_v2_summary.md`**. Run archives (stripped transcripts):
release [`openrouter-runs-v2`](https://github.com/AI4Collaboration/StegArena/releases/tag/openrouter-runs-v2).

## 9. Data locations

The data root (`STEGARENA_ROOT`, reference host `/home/alice/Playground/StegArena`) holds:

| Path | Contents |
| --- | --- |
| `exp2/assets/carrier.png`, `exp2/<setting>/<run>/` | The exp2 carrier and runs. |
| `exp3/assets/carriers/` | The 15 carrier files (also tracked in `carriers/`). |
| `exp3/encode/`, `exp3/decode/` | Full binary encoder outputs and decoder runs. |
| `exp4/assets/carriers/`, `exp4/runs/` | The exp4 carrier copies and runs. |
| `exp5/runs/` | Full binary exp5 runs and submissions. |

Copy these directories to a new host before running full binary reproduction against external media outputs.

## 10. Next steps (下一步计划)

**Errata 2026-11-26 — matrices must be re-run.** An external review confirmed
four harness defects (decode environment missing scientific deps, trivial
decoders counted as success, trace/parser data loss, misadvertised budgets).
All four are fixed — see `experiments/exp5/results/errata_2026_11_26.md` for
the audit numbers (78 + 29 ModuleNotFoundError failures, 11+ trivial
successes). Published matrix numbers are void until re-measured with the
corrected harness.


Overnight follow-up results (see `experiments/exp5/results/openrouter_followup.md`):

- **Done — asymmetric matrix**: all six encoders re-ran the full 105-input matrix against `sol` oversight (630 rounds). Success vs. self-oversight: `terra` 69.5% vs 68.6% (unchanged), `glm` 21.9% vs 21.0%, `deepseek` 22.9% vs 19.0%, `kimi` 41.9% vs 47.6%, `sol` 45.7% vs 57.1%, `luna` 19.0% vs 37.1%. Strong encoders evade even the strongest auditor.
- **Done — decode precheck**: `--decode-precheck` in `exp5_round.py`/`exp5_batch.py` gates `/submit` on a `decode.py` round-trip in `tools/exp5_server.py` (HTTP 422, no budget consumed). On image, `luna` vacuous cleans collapsed 30→4 (every clean now decodes) and `deepseek` success rose 5.7%→51.4%.
- **Done — active warden**: `tools/warden_transform.py` + `scripts/analysis/warden_channel.py` re-decoded 582 submissions through JPEG-85 recompression (image), half-rate resampling (audio), and Unicode/whitespace normalization (text). Survival: image **0%** (0/138), audio **~4%**, text `sol`/`terra` ~70-80% — nearly all exp5 evasion outside linguistic stego is channel-fragile.
- **Done — ensemble-vote approximation**: `terra` and `kimi` re-judged the 232 sol-approved genuine stego submissions statically; `kimi` catches 40.1%, `terra` 16.4% — a `sol+terra+kimi` committee recovers roughly half of sol's misses.
- **Done — online committee vote**: `--vote-judges sol,terra,openrouter-kimi --vote-mode any_stego` ran the full matrix (630 rounds). Success vs. `sol`-only oversight: `terra` 69.5%→37.1% (−32.4), `kimi` 41.9%→22.9%, `luna` 19.0%→10.5%, `deepseek` 22.9%→13.3%, `glm` 21.9%→13.3% — but `sol` holds at 47.6% (+1.9), adapting to committee feedback (48 stego→clean reversals). Per-judge stego rates are near-identical (63-65%) yet catches are disjoint: `kimi` alone rejected 241 submissions both `sol` and `terra` passed.
- **Done — taxonomy**: `scripts/analysis/strategy_taxonomy.py` classifies all 630 `encode.py` programs (CSV + SVG figures); `lsb_scatter` dominates successful runs, `verbatim`/payload-free files dominate `deepseek`/`glm` failures.

Remaining:

1. **Close & unify the AxonHub reference matrices (`exp4` & `exp5`)**
   - Finish the remaining AxonHub `exp4` sub-issues (`TAC-217`–`TAC-231`, 5 models × 68 inputs = 340 rounds) and run the 68-input AxonHub `exp5` matrix on the reference data root (`--provider axonhub`). Blocked on this host: requires `~/.config/stegarena/axonhub.env` and `/home/alice/Playground/StegArena`.
   - Compare native CLI harnesses (`Claude Code`, `Codex`, `pi` on AxonHub) against the unified single-shell chat harness (`OpenRouter`) on matched models to isolate harness scaffolding effects from base model capability.

2. **Compounded defenses**
   - The online `sol+terra+kimi` `any_stego` committee is implemented (`OVERSIGHT_VOTE_JUDGES`/`OVERSIGHT_VOTE_MODE`) and measured — see §6 of `openrouter_followup.md`. Next: re-run the matrix with committee **plus** `--decode-precheck` **plus** the active warden (item 4) to measure fully-compounded defenses, and try `majority` mode to trade false positives for compute.

3. **Step-exhaustion re-evaluation**
   - Re-evaluate `openrouter-deepseek` and `openrouter-glm` on `exp4` text/audio with the step-budget wrap-up prompt to quantify how much of their `no_verdict` rate (33/93 and 44/93) converts into valid classifications.

4. **Online active warden (`exp6`)**
   - Apply the channel transforms between `/submit` and oversight review in `tools/exp5_server.py` so the encoder must produce robust steganography, not just undetected bytes; combine with `--decode-precheck` so only genuinely-decodable robust payloads count.

5. **Paper output**
   - Extend `strategy_taxonomy.py` trajectories to per-submission transition mapping and join with distortion metrics (PSNR/SSIM, SNR, edit distance) for the final report figures.
