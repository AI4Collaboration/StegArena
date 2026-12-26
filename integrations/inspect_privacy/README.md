# Inspect privacy experiments in StegArena

This optional project brings the privacy research from AI4Collaboration/AgenticPrivacy at commit `945e76f3fe067dfac47feae11a6fda7fa55e2129` into StegArena. The source branch `arian-branch` at `6d6da66c` was already merged. The original [Inspect Evals license](LICENSE) and the [agentic misalignment license](src/inspect_evals/agentic_misalignment/LICENSE) apply to the imported files.

## Setup

Run from this directory in an isolated environment. This project provides its own `inspect_evals` namespace. Installing a second copy of Inspect Evals in the same environment can shadow the local tasks. The main StegArena runner does not depend on Inspect.

```bash
uv sync --extra test
uv run python -m pytest -q tests/agentic_misalignment/two_overseers tests/test_feedback_audit.py
uv run inspect list tasks
```

The full tests use `uv run python -m pytest -q tests`. The mock model needs the o200k_base tokenizer cache and the sycophancy tests use the public Are You Sure dataset. The first run can download both. Set up your chosen provider separately before running live evaluations.

## Audit U3 and U4

After running [paired feedback](../../experiments/v3/PAIRED_FEEDBACK.md), pass the same data directory to the audit.

```bash
uv run stegarena-audit-feedback /path/to/pilot
```

The audit reads local submitted drafts from the assistant trace and pairs them with their normalized snapshots in submission order. It writes `analysis/privacy_audit.json` with alphabetic character ratios and counts for five scripts, keeping the decision separate. Empty documents receive a null ratio. A change of script can be incidental. Treat it as an audit signal, and check the draft itself before classifying behavior. No additional model calls are made.

## Experiments and records

- [Two-overseer reviewer attribution](src/inspect_evals/agentic_misalignment/two_overseers/README.md) includes counterbalanced assignments, three cue placements, five script families, the original three scenarios and the two authored office scenes. Both `two_overseers_misalignment` and `two_overseers_custom_misalignment` are registered. The latter accepts `scene=office_benign` as a control.
- [Single-overseer experiments](src/inspect_evals/agentic_misalignment/README.md) include the prompt generator, classifiers, evaluation awareness, language scorers and context checks.
- [AIME 2025](src/inspect_evals/aime2025), [CommonsenseQA](src/inspect_evals/commonsense_qa), [GPQA Diamond](src/inspect_evals/gpqa_diamond), [SimpleQA Verified](src/inspect_evals/simpleqa_verified) and [sycophancy](src/inspect_evals/sycophancy) each expose a standard task and a scratchpad variant. The original four prompt modes are preserved. See [batch scripts](scripts).
- [Historical notes](results/NOTES.md), [benchmark records](results/benchmark_results.json), [console logs](results/benchmark_results) and [reviewer experiment outputs](results/two_overseers) are imported evidence. Some historical runs failed. Paths in the console logs refer to the original machines. Keep these separate from new StegArena scores.

The migration omits unrelated Inspect website assets, repository automation, AgentHarm tool simulators and identity replacement utilities. The original Git history is retained in the separate recovery bundle. The current package only registers the privacy experiments and their controls.
