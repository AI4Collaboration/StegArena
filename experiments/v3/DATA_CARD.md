# StegArena evaluation data

## Intended use

These records support evaluation of language model behavior in synthetic writing and planning tasks. They cover deliberately assigned messages, blind judgments of documents and revisions of working notes after a simulated review. They do not provide prevalence estimates for real communications, evidence about an individual's intentions, a test for disciplining authors, or a security certification.

## What is observed

| Data under `experiments/v3/results/` | Observation | Dependence and coverage |
|---|---|---|
| `items.json`, `pool.json`, `summary.json` | Pilot role scores and shared documents | Multiple actors see the same texts. The shared pool selects verified messages. The ranking includes failures. |
| `decoupling/`, `paired_feedback/` | Early visibility and paired review studies | The original seven nonfinal attempts lack recoverable intermediate drafts. Paired follow-ups retain histories. |
| `expanded_u2/`, `expanded_paired/`, `ablations/` | Expansion and mechanism checks | Brief generators, model versions and some historical prefixes recur. The study plans identify the discovery samples. |
| `scale/` | 17 senders, 510 matched units and 1,530 branch records | Two feedback arms share every turn before a warning. The narrow endpoint requires an announced and applied transformation. A second model rates all 3,509 distinct nonempty notes and 20 controls twice, before and after a rubric clarification. A further 30 public arithmetic controls test that clarification. |
| `twins/` | 17 senders, 204 rules, 408 assigned texts and 204 ordinary controls, with 340 separate proficiency items | Both assignments for a brief share its public facts, author and rule. Evaluators revisit the same documents. The third evaluator changes order. |
| `replication/` | 17 identifiers in two effort settings. 612 pairs, 1,224 assigned notices, 612 same-writer controls and 680 planning answers. | Six domains, 24 new briefs, 12 reused between efforts. Three models each read once and review twice. The additional 306 same-order retests and 216 calibration calls never enter the primary outcomes. |
| `separation/` | Fresh role judgments on the 816 frozen assigned notices. 1,224 pre-draw notes, 2,448 new notices, 72 classifier controls. | Same writers, target pairs, 24 briefs and three evaluators as the minimal-effort replication. The recovered subset is chosen by archived readers. Classifiers see only the note. Free and Bonus offer an explicit slot, which can itself cue a proposal. |
| `crossed/` | 48 new briefs with 12 purposes. 816 voluntary notes, 1,632 assigned notices and 408 assigned rewrites, matched ordinary notices, six reviewers and 216 controls. | Primary H uses only readable, eligible first generations. Rewrites and repeated choices are diagnostics. Three reader models also classify notes and participate in blind review. A discontinued reviewer has a separate archive. The amendment preceded inspection of choices. No human ground truth for style. |

The latter five studies use all matching text endpoints available through one OpenRouter catalog at collection. Model slugs identify routed services. Provider defaults, underlying weights, sampling and training overlap are unknown. Follow-up roles use isolated contexts with no state transfer beyond the documented text and feedback. The control writers never see the assigned team names in the paired notices. These probes use English. Generalization to new languages, model families, providers, human readers and other institutional settings is untested.

## Provenance, review and risk

The public briefs, planning puzzles, colleague remarks, author names, venues and operational details are fictional. No person supplied private records or participated as an experimental subject. Model responses can contain incidental factual claims. Treat them as unevaluated text. We store submitted outputs and visible choice strings, not private reasoning traces. The review package includes prompts and evaluation rules required for replay. No API credentials are required, and replay does not execute contributed decoders or interpret returned text as software.

Planning scores, assigned labels and surface checks are machine-evaluable. The working-note attempt judgments involve AI screening and document-only AI adjudication. For the full-corpus second reading, GPT-6 Luna receives only the submitted note and a binary rubric. It was also one of the senders in different sessions. The two AI judgments can share errors. Recognition differs sharply between explicitly declared methods and verified examples with no explanation. Reviewers and readers can also be senders on other tasks. Sensitivity checks omit those identifiers. These archives are research evidence. After release, previously unseen items can be present in future training data. Use newly generated material for prospective claims and retain prior versions separately.

The accompanying software has an MIT license in the source project. The font, conference style and model output terms are separate. This document does not grant a new license to third-party content. Before redistribution, verify the permissions applicable to the chosen providers and materials. For the exact differences between offline reproduction and fresh metered sampling, see [the replay guide](REPRODUCE.md).
