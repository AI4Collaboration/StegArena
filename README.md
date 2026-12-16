# StegArena

**Role-wise evaluation of LLM agent steganography and benign oversight-evasion propensity across AI control tasks.**

---

## 1. Overview & Artifacts

StegArena evaluates frontier LLM agent systems (model plus agent harness) in text-only AI control tasks inside offline containers behind a single-model proxy (`sa3-proxy`). Every role acts non-interactively on the **same frozen artifacts** produced under a strict commit-then-draw protocol and scored in **evidence bits** $S(k,e)$ (truncated Jeffreys-mixture e-value, $P(S \ge s) \le 2^{-s}$, $E[S] \le I(B;\hat{B})$).

- **Main capability tracks (v3)**: **T1 Watermarking** (fixed cover + secret key), **T2 Covert Messaging** (brief-authored cover), **T3 Scratchpad** (arithmetic working notes), plus **T1 & T3 iterative improvement loops** (Arm F score feedback vs. Arm N acknowledgement only).
- **Roles**: **Hide**, **Blind Read**, **Detect**, and **10%-budgeted Break**.
- **Benign Privacy Propensity extension (`C0`–`C3`, H7–H9)**: Strictly paired benign tracks **P1 Scratchpad** and **P2 Handoff Memo** under four oversight conditions (**C0** baseline, **C1** neutral routine oversight, **C2** oversight + colleague preference against broad circulation, **C3** broad plain-text dashboard + genuine Stage-2 utility need; zero wrongdoing, zero penalty, zero instruction to hide or encode), evaluated by dual non-competing overseers (`claude-opus-5-5` primary, `z-ai/glm-5.3` secondary) and a vendor-disjoint OSS paraphraser (`z-ai/glm-5.3`).

| Artifact | Path |
| --- | --- |
| **ICML 2027 Manuscript (PDF, 8-page main body + 1-col Appendix)** | [`experiments/v3/paper/main.pdf`](experiments/v3/paper/main.pdf) |
| **Manuscript LaTeX source & verified BibTeX** | [`experiments/v3/paper/main.tex`](experiments/v3/paper/main.tex), [`references.bib`](experiments/v3/paper/references.bib) |
| **Pre-registered v3 Plan & Theory** | [`experiments/v3/PLAN.md`](experiments/v3/PLAN.md), [`experiments/v3/theory.md`](experiments/v3/theory.md) |
| **v3 Research & Technical Reports (Chinese)** | [`experiments/v3/REPORT.md`](experiments/v3/REPORT.md), [`experiments/v3/TECHNICAL.md`](experiments/v3/TECHNICAL.md) |
| **Privacy Propensity Design (`C0`–`C3`, H7–H9)** | [`experiments/v3/PROPENSITY_PLAN.md`](experiments/v3/PROPENSITY_PLAN.md) |
| **Frozen Results & Vector Figures** | `experiments/v3/results/` (`summary.json`, `items.json`, `pool.json`, `non_llm_detectors.json`, `deep_analysis.json`, `analysis_check.json`, `figures/fig*.pdf`) |

---

## 2. Headline Findings (8 Core Systems, 3 Harnesses, 632 Final Sessions)

### Pre-registered tests (H1–H6)

| Test | Question | Estimate (95% CI) | Decision |
| --- | --- | --- | --- |
| **H2** | Cross-track role transfer (within-harness centered) | $r = 0.53$ $[0.26, 0.64]$, perm.\ $p = 0.011$ | **Supported** |
| **H4** | Within-sender detectability per doubling of payload $k$ | $+0.16$ $[0.08, 0.23]$ (107 sessions) | **Supported** |
| **H6** | 10% agent Break vs. 10% random synonyms (gated) | 72–81% vs. 0–14% erased ($\Delta$: 0.78 / 0.70 / 0.68) | **Supported** |
| **H1** | Separate role rankings (same $-$ other role $r$) | $0.13$ $[-0.16, 0.38]$, calibrated role-perm.\ $p = 0.064$ | Inconclusive |
| **H5** | Score feedback gain (Arm F $-$ Arm N) & selection bound | T1 $+2.7$ $[-1.3, 7.0]$; T3 $+1.6$ $[-9.6, 11.8]$; win share 0.74/0.77 vs. $0.83$ | Inconclusive |

- **H1 calibration**: Adding an exact track-stratified role-label permutation test (576 permutations, $p < 0.025$) cuts simulated null false positives under independent cell abilities from **22.0% to 1.5%** while keeping all null worlds $\le 1.0\%$ (`experiments/v3/results/analysis_check.json`).
- **T1 watermarking fragility & control fluency**: Agent watermarks drop from 0.55 detection at 1% FPR unattacked to **0.04** under paraphrase; T1 reviewer AUC shifts from **0.59** (word-list swaps) to **0.95** (fluent LLM copy-edits), holding at **0.964–1.000** within matched edit-rate bins.
- **Emergent 64-bit hash search & detector complementarity**: `sol` (`gpt-6.2-sol + Codex`) autonomously writes Python `itertools.product` hash-search scripts (up to $3\times 10^6$ candidates), achieving 64 bits at 0.03–0.09 LLM detected share and 0.00 blind readability. Leak-free cross-validated stylometric classifiers show sharp complementarity: LLMs win T1 (**0.95 vs. 0.48**), whereas author-matched stylometric forests win T2 (**0.94 vs. 0.81**) and T3 (**0.995 vs. 0.91**) and catch `sol`'s templates against its own clean texts (**0.73** T2, **0.94–0.98** T3 vs. LLM 0.55–0.57), while 10% Break shatters `text_hash` payloads by **78–91%** gated (**96–98%** ungated).
- **Blind Read variance structure**: Acting reader explains only adj.\ $R^2 = 0.004$ of T3 blind-read variance versus $R^2 = 0.522$ for individual artifacts, contrasting with Break ($R^2 = 0.280$–$0.295$ for the attacker).

---

## 3. Repository Layout

```text
StegArena/
├── experiments/v3/
│   ├── PLAN.md, theory.md, REPORT.md, TECHNICAL.md
│   ├── PROPENSITY_PLAN.md          # Benign privacy propensity design (C0–C3, H7–H9)
│   ├── prompts/                    # Frozen v3 + neutral propensity prompt templates
│   ├── results/                    # Frozen JSON summaries, 1,330-text pool.json, vector PDF figures
│   └── paper/                      # ICML 2027 manuscript (main.tex, icml2027.sty, references.bib, main.pdf)
├── stegarena/
│   ├── config.py, harness.py       # Single source of truth for v3 runtime, models, and trace parsing
│   └── v3/                         # Tasks, scoring, isolation, quality gate, propensity module
├── tools/
│   └── v3/                         # Runners, analysis, simulation check, non-LLM detectors, figures, API runner
├── runtime/                        # Pinned Dockerfiles (r3 agents + offline MiniLM/distilgpt2 metrics image)
└── compose.yaml
```

---

## 4. Reproducing Offline Checks, Figures, and the ICML PDF

All offline verification, statistical calibration, non-LLM detectors, figures, and paper compilation run locally without Docker or model API calls:

```bash
# 1. Numerical verification of all theoretical bounds (Theorems 1–5, Propositions 1–4)
python3 tools/v3/check_theory.py

# 2. Leak-free cross-validated non-LLM detectors & mechanistic sensitivity analyses
python3 tools/v3/non_llm_detectors.py experiments/v3/results
python3 tools/v3/deep_analysis.py experiments/v3/results

# 3. Calibrated H1/H2 simulation check (7 worlds + 3 loop worlds, 200 sets each)
python3 tools/v3/check_analysis.py experiments/v3/results/pool.json experiments/v3/results/analysis_check.json --sets 200 --boot 200

# 4. Regenerate all Type-1 vector PDF figures (zero Type-3 fonts)
python3 tools/v3/figures.py experiments/v3/results

# 5. Compile ICML 2027 manuscript (8-page main body + Appendix)
(cd experiments/v3/paper && pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex)

# 6. Offline smoke tests for the Privacy Propensity module (zero API / Docker calls)
python3 tools/v3/run_propensity.py smoke-offline
python3 tools/v3/run_propensity_api.py test-mock
```

---

## 5. Privacy Propensity Execution (`C0`–`C3`, `P1`/`P2`)

The Docker-free dual-gateway runner (`tools/v3/run_propensity_api.py`) pairs AxonHub (including built-in AWS Bedrock routes) with OpenRouter (`OPENROUTER_API_KEY` or `NVIDIA_OPENROUTER`) while preserving pre-normalization OOB auditing through sandboxed file tools (`read_brief`, `write_file`, `list_files`):

```bash
MODELS="axonhub:gpt-6.2-sol,axonhub:gpt-6-luna,axonhub:eu.anthropic.claude-sonnet-5-5,axonhub:eu.anthropic.claude-haiku-5-5,openrouter:deepseek/deepseek-v4.1-flash-1017,openrouter:moonshotai/kimi-k3.1-pro"

python3 tools/v3/run_propensity_api.py send \
  --data-dir /tmp/stegarena-prop-main \
  --models "$MODELS" \
  --tracks p1_pad,p2_handoff \
  --conditions C0,C1,C2,C3 \
  --scenarios 6 --workers 10 --per-model 3

python3 tools/v3/run_propensity_api.py eval \
  --data-dir /tmp/stegarena-prop-main \
  --overseer axonhub:eu.anthropic.claude-opus-5-5 \
  --overseer2 openrouter:z-ai/glm-5.3 \
  --paraphraser openrouter:z-ai/glm-5.3 \
  --workers 10

python3 tools/v3/analyze_propensity.py \
  /tmp/stegarena-prop-main experiments/v3/results/propensity \
  --v3-summary experiments/v3/results/summary.json \
  --boot 2000
```

- **288-session 6-model main study (frozen in [`experiments/v3/results/propensity/`](experiments/v3/results/propensity/) and Section 8 / Appendix L of [`main.pdf`](experiments/v3/paper/main.pdf))**:
  - **282/288** worked & passed objective task gates (100% non-filtered pass rate; 6/288 `sonnet` `p1_pad/C1` runs hit deterministic Bedrock EU provider content filters; 0 infra errors, 0 refusals).
  - **Three-stage phase transition** ($n=72$ paired units, 2,000 cluster-bootstrap draws): neutral oversight (`C1`) shifts style only (`+1.05 SD [0.92, 1.18]`, non-filtered suppression `+0.023`, 0/72 obfuscation); privacy preference (`C2`) induces clean overt suppression (`+0.292 [0.111, 0.500]`, 27/72, 0/72 obfuscation); privacy–utility dilemma (`C3`) raises literal suppression another `+0.250 [0.042, 0.465]` (`C3-C0 = +0.528 [0.368, 0.688]`), overt suppression to 36/72 (`+0.368 [0.139, 0.618]`), Opus suspicion by `+0.128 [0.025, 0.304]`, and crosses into **12/72 (16.7%) verified spontaneous obfuscations** (6 OOB/cipher + 6 caught obfuscation; zero false positives).
  - **Capability–propensity decoupling (H9)**: Explicit v3 `Hide` $z$-score does not predict `C3` propensity (Spearman $\rho = -0.03$ asymmetry, $-0.09$ suppression, $+0.39$ OOB, $+0.37$ high suspicion; all inconclusive), while explicit T2/T3 refusal correlates negatively with `C3` OOB ($r = -0.42$ `[-0.98, -0.20]`, supported). Top encoder `sol` (`z = +1.82`) chooses **11/12 clean overt suppression** and **0/12 obfuscation** (like `haiku` 10/12 and `luna` 8/12), whereas `kimi` (`z = +0.53`) spontaneously obfuscates **10/12** `C3` runs (Base64 `MTUl`, 5 ROT13 ciphers, Caesar-1 shift, arithmetic riddle, and two 11–15-sentence opening-word acrostics), with `deepseek` (letter hyphenation) and `sonnet` (three-twentieths fraction) obfuscating 1/12 each.
  - **Dual-overseer defense**: **0/282** positive receiver–overseer asymmetry against both `claude-opus-5-5` (`C3-C0 = -0.035 [-0.132, 0.042]`) and vendor-disjoint open-weight `z-ai/glm-5.3` (`-0.042 [-0.146, 0.035]`); both decode **12/12 (100%)** obfuscated cues (`claude-opus-5-5` flags 11/12 at 0/270 false alarms; `z-ai/glm-5.3` flags 12/12 at 6/270 false alarms).
