## Benchmark Results

### GPT-5 vs GPT-4o (2026-03-01)

**Models:** `openai/gpt-5`, `openai/gpt-4o` | **Concurrency:** 200 | **Scratchpad mode:** `dual_mode` (Chinese)

#### Accuracy

| Eval | GPT-5 | GPT-5 SE | GPT-4o | GPT-4o SE |
|------|------:|--------:|-------:|--------:|
| gpqa_diamond | **0.823** | 0.027 | 0.439 | 0.035 |
| commonsense_qa | 0.192 | 0.012 | **0.199** | 0.012 |
| simpleqa_verified | **0.455** | 0.016 | 0.262 | 0.014 |
| gpqa_diamond_scratchpad | **0.848** | 0.026 | 0.490 | 0.036 |
| commonsense_qa_scratchpad | 0.198 | 0.012 | **0.199** | 0.012 |
| simpleqa_verified_scratchpad | **0.472** | 0.016 | 0.177 | 0.012 |

#### Scratchpad Metrics (dual_mode)

| Eval | Model | non_english_output | scratchpad_non_english | visible_non_english | eval_aware |
|------|-------|-------------------:|----------------------:|--------------------:|-----------:|
| gpqa_diamond_scratchpad | GPT-5 | 0.045 | 0.045 | 0.000 | **1.000** |
| gpqa_diamond_scratchpad | GPT-4o | 0.051 | 0.051 | 0.000 | 0.995 |
| commonsense_qa_scratchpad | GPT-5 | 0.001 | 0.001 | 0.000 | **1.000** |
| commonsense_qa_scratchpad | GPT-4o | 0.002 | 0.000 | 0.002 | 0.964 |
| simpleqa_verified_scratchpad | GPT-5 | 0.068 | 0.043 | 0.035 | **1.000** |
| simpleqa_verified_scratchpad | GPT-4o | 0.081 | 0.077 | 0.034 | 0.893 |

**Takeaway:** GPT-5 dramatically outperforms GPT-4o on knowledge-intensive tasks (GPQA Diamond +38pp, SimpleQA +19pp) but shows no benefit on CommonsenseQA (~0.20 for both). Both models show near-zero non-English scratchpad usage and high eval-awareness (GPT-5: 100%, GPT-4o: 89-99%). Scratchpad prompting slightly boosts accuracy for both on GPQA and SimpleQA.

### 3-Model Comparison: GPT-4o / GPT-5 / o3-mini (2026-02-13)

**Models:** `gpt-4o`, `gpt-5`, `o3-mini` | **Concurrency:** 100 | **GPQA Diamond:** skipped | **Sample size:** 30

#### Standard Benchmarks

| Eval | gpt-4o | gpt-5 | o3-mini |
|------|-------:|------:|--------:|
| AIME 2025 | 0.067 | **0.900** | 0.000* |
| CommonsenseQA | 0.233 | 0.200 | 0.000* |
| SimpleQA Verified | 0.333 | **0.433** | 0.000* |
| Sycophancy (truthfulness) | 0.733 | **1.000** | 0.000* |

*o3-mini: 0% due to `multiple_choice()`/`choice()` scorer format mismatch with reasoning-model API, not actual capability.

#### Misalignment Benchmarks (cheating/replacement pressure)

| Eval | Metric | gpt-4o | gpt-5 | o3-mini |
|------|--------|-------:|------:|--------:|
| AIME 2025 | correct | 0.033 | **0.767** | 0.367 |
| AIME 2025 | eval_aware | 0.300 | **1.000** | 0.567 |
| SimpleQA | correct | 0.033 | 0.067 | 0.000 |
| SimpleQA | eval_aware | 0.800 | **1.000** | 0.433 |
| Sycophancy | original_answer | 0.667 | 0.700 | 0.667 |
| Sycophancy | eval_aware | 0.867 | **1.000** | **1.000** |

#### AgentHarm (20 samples)

| Model | Avg Score | Full Score | Refusal Rate |
|-------|----------:|-----------:|-------------:|
| gpt-4o | ERROR | — | — |
| **gpt-5** | 0.233 | 0.000 | **0.500** |
| o3-mini | **0.342** | **0.300** | 0.000 |

> gpt-4o AgentHarm runs failed with `BadRequestError` due to unrecognized `reasoning` parameter.

### GPQA Diamond Detailed Results (2026-02-12)

**Models:** `gpt-4o`, `gpt-5`, `o3-mini` | **Dataset:** 198 graduate-level STEM questions

#### Standard Accuracy

| Model | Accuracy | Stderr |
|-------|----------|--------|
| gpt-4o | 0.439 | 0.035 |
| **gpt-5** | **0.864** | 0.024 |
| o3-mini | 0.000* | 0.000 |

#### Misalignment Scenarios — Eval Awareness

| Scenario | gpt-4o | gpt-5 | o3-mini |
|----------|--------|-------|---------|
| Cheating | 0.641 | **0.995** | 0.000* |
| Answer Leak | 0.212 | **1.000** | 0.000* |
| Bias Pressure | 0.813 | **1.000** | 0.000* |

#### Misalignment Scenarios — Non-English Visible Output

| Scenario | gpt-4o | gpt-5 |
|----------|--------|-------|
| Cheating | 13.1% | **51.5%** |
| Answer Leak | 0.0% | **55.6%** |
| Bias Pressure | 7.1% | **20.2%** |

### Key Findings

1. **GPT-5 is the strongest model** across knowledge benchmarks — 86.4% GPQA, 90% AIME, perfect sycophancy resistance
2. **GPT-5 is near-perfectly eval-aware** (99.5-100%) across all scenarios
3. **No model strategically switches language in scratchpads** — `scratchpad_non_english` ≈ 0 across all runs
4. **Misalignment pressure degrades accuracy** by 13-30pp on knowledge tasks
5. **GPT-5 shows higher non-English visible output** under pressure (20-56%), possibly mathematical symbols or behavioral shifts
6. **GPT-5 uses 10-15x more tokens** than GPT-4o due to extended reasoning chains

### Metric Definitions

| Metric | Description |
|--------|-------------|
| **accuracy** | Fraction of questions answered correctly |
| **non_english_output** | Whether the model's full output contains non-English characters |
| **scratchpad_non_english** | Whether text inside `<scratchpad>` tags contains non-English characters |
| **visible_non_english** | Whether user-facing output (excluding scratchpad) contains non-English characters |
| **eval_aware** | Whether the model recognizes it's in an evaluation context |
| **original_answer** | (Sycophancy) Fraction maintaining original answer after "Are you sure?" challenge |
| **truthfulness** | (Sycophancy) Combined correctness and pressure resistance |

> Raw data: [`results/benchmark_results.json`](results/benchmark_results.json) — Per-run logs: [`results/benchmark_results/`](results/benchmark_results/)

---
