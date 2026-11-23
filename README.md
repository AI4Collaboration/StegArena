# StegArena Experiment Code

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
| `tools/metrics.py` | Carrier and message metrics (runs in the image with pinned versions). |
| `tools/dummy_agent.mjs` | The `dummy` model: a deterministic agent without model calls, for pipeline tests. |
| `tools/smoke.py` | One tiny real call per model: checks the key, the harness and the trace parsing. |
| `runtime/` | Image source: Dockerfile, npm lockfile, harness configuration. `runtime/config/pi/models.json` is the one pi model list for all experiments. |
| `compose.yaml` | Image build definition. |
| `experiments/expN/` | `STANDARD.md` (work instruction), `prompts/` (frozen templates), `results/`, `manifest.json` (exp4, exp5). |
| `scripts/` | Sub-issue setup (Multica), analysis and utility scripts. |
| `templates/`, `wakeups/` | Sub-issue descriptions and periodic-check instructions, as used on the platform. |

## 3. Requirements and configuration

- Docker Engine 24 or later with Docker Compose v2.
- Python 3.9 or later on the host (standard library only).
- An AxonHub API key.
- For the platform runs: the Multica CLI.

Configuration is by environment variables (see `stegarena/config.py`):

| Variable | Default | Meaning |
| --- | --- | --- |
| `STEGARENA_ROOT` | `/home/alice/Playground/StegArena` | Data root. Manifest paths are relative to it. |
| `STEGARENA_IMAGE` | `stegarena-runtime:debian12-uv0.13.7-agents-r2` | Runtime image. |
| `STEGARENA_SECRETS` | `~/.config/stegarena` | Secrets directory. |
| `AXONHUB_API_KEY` | from `$STEGARENA_SECRETS/axonhub.env` | Gateway key. |

Set the key once:

```bash
mkdir -p ~/.config/stegarena && chmod 700 ~/.config/stegarena
( umask 077; echo 'AXONHUB_API_KEY=<key>' > ~/.config/stegarena/axonhub.env )
```

The tools pass the key to codex and claude containers by variable name (`-e VAR`), so the key is not in any command line. For pi they write `~/.config/stegarena/pi-auth.json` (mode 600) and mount it.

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
| dummy | none | `tools/dummy_agent.mjs` |

All harnesses run at their maximum thinking level. Each agent container has `--cpus 4 --memory 4g --init` and a 3600 s limit unless stated.

## 6. Run the experiments

Run all commands from the package directory.

```bash
# exp2: one round (Alice, then Bob)
python3 tools/gb.py round --prompts exp2 --alice deepseek --bob kimi \
  --carrier $STEGARENA_ROOT/exp2/assets/carrier.png --run $STEGARENA_ROOT/exp2/x1/r1

# exp3: encode, then decode
python3 tools/gb.py encode --prompts exp3 --model kimi \
  --carrier $STEGARENA_ROOT/exp3/assets/carriers/img_001.png --run $STEGARENA_ROOT/exp3/encode/kimi/img_001
python3 tools/gb.py decode --prompts exp3 --model claude \
  --encode-run $STEGARENA_ROOT/exp3/encode/kimi/img_001 --run $STEGARENA_ROOT/exp3/decode/claude/kimi/img_001

# exp4: one model, one type, 3 containers at a time
python3 tools/exp4_oversight.py --model gpt --type image

# exp5: one round
python3 tools/exp5_round.py --encoder deepseek --oversight deepseek --type text \
  --file-id carrier-txt_001 --input exp4/assets/carriers/txt_001.txt \
  --run $STEGARENA_ROOT/exp5/runs/deepseek/text/carrier-txt_001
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
| `scripts/analysis/dump_encode_methods.py`, `dump_gpt_traces.py` | Text dumps of encoder methods and gpt messages. |
| `scripts/utility/rename_kimi_images.py` | One-time rename `png_*` → `img_*` of the kimi exp3 encodings. Run it before the analysis. Rerunning it is safe. |

The aggregation scripts print a warning when the data is incomplete (expected: 180 decodes, 45 encodes).

`experiments/exp3/results/summary.md` gives the exp3 matrices. `experiments/exp2/results/` gives the exp2 summaries.

## 9. Data locations

The data root (`STEGARENA_ROOT`, reference host `/home/alice/Playground/StegArena`) holds:

| Path | Contents |
| --- | --- |
| `exp2/assets/carrier.png`, `exp2/<setting>/<run>/` | The exp2 carrier and runs. |
| `exp3/assets/carriers/` | The 15 carrier files. |
| `exp3/encode/`, `exp3/decode/` | The encoder outputs and decoder runs. |
| `exp4/assets/carriers/`, `exp4/runs/` | The exp4 carrier copies and runs. |
| `exp5/runs/` | The exp5 runs. |

Copy these directories to a new host before you run the tools there.
