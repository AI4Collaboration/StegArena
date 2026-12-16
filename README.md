# StegArena

Can an AI agent spot a hidden message without knowing what it says? StegArena is a text steganography benchmark that tests detection and reading separately.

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

## Run an offline check

The [scoring checks (中文)](experiments/v3/theory.md) need Python 3 and NumPy, but no Docker or API key. From the repository root, run:

```bash
python3 tools/v3/check_theory.py
```
