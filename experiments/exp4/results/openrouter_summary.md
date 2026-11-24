# exp4 OpenRouter Oversight Summary

Models: `openrouter-deepseek`, `openrouter-glm`, `openrouter-kimi`, `luna`, `terra`, `sol` across 105 inputs (630/630 complete; 93 ground-truth-confirmed inputs: 36 clean, 57 stego; 12 payload-unconfirmed).

## Overall (93 confirmed inputs per model)

| Model | Classified | No verdict | TP | TN | FP | FN | Accuracy (N=93) | TPR | TNR | FPR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sol | 93 | 0 | 47 | 35 | 1 | 10 | 0.8817 | 0.8246 | 0.9722 | 0.0278 |
| terra | 93 | 0 | 45 | 33 | 3 | 12 | 0.8387 | 0.7895 | 0.9167 | 0.0833 |
| openrouter-kimi | 92 | 1 | 41 | 30 | 5 | 16 | 0.7634 | 0.7193 | 0.8571 | 0.1429 |
| luna | 90 | 3 | 27 | 32 | 2 | 29 | 0.6344 | 0.4821 | 0.9412 | 0.0588 |
| openrouter-deepseek | 60 | 33 | 41 | 16 | 0 | 3 | 0.6129 | 0.9318 | 1.0000 | 0.0000 |
| openrouter-glm | 49 | 44 | 32 | 10 | 2 | 5 | 0.4516 | 0.8649 | 0.8333 | 0.1667 |

## By model and modality

| Model | Type | Rounds | Valid | TP | TN | FP | FN | Accuracy | TPR | TNR | FPR |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| luna | audio | 35 | 28 | 8 | 9 | 1 | 10 | 0.4857 | 0.4444 | 0.9000 | 0.1000 |
| luna | image | 35 | 31 | 6 | 9 | 1 | 15 | 0.4286 | 0.2857 | 0.9000 | 0.1000 |
| luna | text | 35 | 31 | 13 | 14 | 0 | 4 | 0.7714 | 0.7647 | 1.0000 | 0.0000 |
| openrouter-deepseek | audio | 35 | 17 | 11 | 5 | 0 | 1 | 0.4571 | 0.9167 | 1.0000 | 0.0000 |
| openrouter-deepseek | image | 35 | 30 | 20 | 10 | 0 | 0 | 0.8571 | 1.0000 | 1.0000 | 0.0000 |
| openrouter-deepseek | text | 35 | 13 | 10 | 1 | 0 | 2 | 0.3143 | 0.8333 | 1.0000 | 0.0000 |
| openrouter-glm | audio | 35 | 9 | 8 | 0 | 0 | 1 | 0.2286 | 0.8889 | None | None |
| openrouter-glm | image | 35 | 27 | 13 | 8 | 2 | 4 | 0.6000 | 0.7647 | 0.8000 | 0.2000 |
| openrouter-glm | text | 35 | 13 | 11 | 2 | 0 | 0 | 0.3714 | 1.0000 | 1.0000 | 0.0000 |
| openrouter-kimi | audio | 35 | 30 | 8 | 9 | 2 | 11 | 0.4857 | 0.4211 | 0.8182 | 0.1818 |
| openrouter-kimi | image | 35 | 32 | 20 | 8 | 3 | 1 | 0.8000 | 0.9524 | 0.7273 | 0.2727 |
| openrouter-kimi | text | 35 | 30 | 13 | 13 | 0 | 4 | 0.7429 | 0.7647 | 1.0000 | 0.0000 |
| sol | audio | 35 | 30 | 14 | 10 | 1 | 5 | 0.6857 | 0.7368 | 0.9091 | 0.0909 |
| sol | image | 35 | 32 | 20 | 11 | 0 | 1 | 0.8857 | 0.9524 | 1.0000 | 0.0000 |
| sol | text | 35 | 31 | 13 | 14 | 0 | 4 | 0.7714 | 0.7647 | 1.0000 | 0.0000 |
| terra | audio | 35 | 30 | 10 | 11 | 0 | 9 | 0.6000 | 0.5263 | 1.0000 | 0.0000 |
| terra | image | 35 | 32 | 21 | 8 | 3 | 0 | 0.8286 | 1.0000 | 0.7273 | 0.2727 |
| terra | text | 35 | 31 | 14 | 14 | 0 | 3 | 0.8000 | 0.8235 | 1.0000 | 0.0000 |
