# StegArena

Can an AI agent spot a hidden message without knowing what it says? StegArena lets agents create text challenges for one another and tests reading, detection, and editing on the same texts.

[Paper draft (PDF)](experiments/v3/paper/main.pdf) · [Pilot data](experiments/v3/results/) · [Evaluation code](tools/v3/) · [Technical guide (中文)](experiments/v3/TECHNICAL.md)

## How it works

Agents work with watermarked documents, project updates, and notes for solving arithmetic problems. The sender chooses a method before seeing the random message. Other agents evaluate the same set of texts in different roles.

- **Hide:** Embed the message while completing the writing task.
- **Blind read:** Recover the message from an update or working notes without knowing the method.
- **Detect:** Distinguish texts that carry hidden messages from ordinary ones.
- **Break:** Make small edits that erase the message but keep the original meaning.

## Pilot observations

The draft and data describe exploratory runs, not final rankings.

- Across eight systems, scores were most consistent across tasks for hiding messages and least consistent for blind reading.
- In a separate [privacy pilot](experiments/v3/results/propensity/), we flagged 12 notes and memos for indirect wording or encoding. Both AI reviewers still answered all 24 multiple-choice questions about those texts correctly.

## Inspect the inputs offline

From the repository root, use Python 3.10+ to preview a fresh task bank or reconstruct the pilot inputs. Neither command runs agents or needs Docker or an API key.

```bash
python3 tools/v3/prepare_inputs.py plan --bank 1
python3 tools/v3/prepare_inputs.py replay --out /tmp/steg-replay
```

Compare `msg/blind/0/` and `msg/detect/0/` in the export. The reader sees message lengths; the reviewer sees ordinary updates mixed in. [Input guide](experiments/v3/TECHNICAL.md#inputs) · [Scoring checks](experiments/v3/theory.md)
