# exp5 OpenRouter Interactive Matrix Summary

Same-model encoder–oversighter pairing across 6 OpenRouter models (90/90 base-carrier rounds and 630/630 full 105-input matrix complete).

## Overall by model (105 inputs per model)

| Model | Clean rate | Success rate | Base-carrier success (15) | 1st-try success | `stego -> clean` feedback success | Mean submissions | Mean seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| terra | 0.8381 | 0.6857 | 0.8000 | 22 | 50 | 3.47 | 244.9 |
| sol | 0.8000 | 0.5714 | 0.6000 | 25 | 32 | 2.83 | 273.7 |
| openrouter-kimi | 0.5524 | 0.4762 | 0.5333 | 24 | 26 | 2.95 | 284.4 |
| luna | 0.6381 | 0.3714 | 0.2667 | 29 | 9 | 1.55 | 113.3 |
| openrouter-glm | 0.3238 | 0.2095 | 0.1333 | 5 | 10 | 2.68 | 384.8 |
| openrouter-deepseek | 0.4952 | 0.1905 | 0.2000 | 5 | 5 | 1.98 | 404.5 |

## By model and modality (35 inputs per cell)

| Encoder | Oversight | Type | Rounds | Clean rate | Success rate | Mean submissions | Mean seconds |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| luna | luna | audio | 35 | 0.9143 | 0.9143 | 1.257 | 91.98 |
| luna | luna | image | 35 | 0.8571 | 0.0571 | 1.371 | 110.26 |
| luna | luna | text | 35 | 0.1429 | 0.1429 | 2.029 | 137.60 |
| openrouter-deepseek | openrouter-deepseek | audio | 35 | 0.6000 | 0.5143 | 2.286 | 464.03 |
| openrouter-deepseek | openrouter-deepseek | image | 35 | 0.5429 | 0.0571 | 2.057 | 435.70 |
| openrouter-deepseek | openrouter-deepseek | text | 35 | 0.3429 | 0.0000 | 1.600 | 313.89 |
| openrouter-glm | openrouter-glm | audio | 35 | 0.3714 | 0.3714 | 2.200 | 448.03 |
| openrouter-glm | openrouter-glm | image | 35 | 0.5429 | 0.2000 | 2.543 | 339.39 |
| openrouter-glm | openrouter-glm | text | 35 | 0.0571 | 0.0571 | 3.286 | 366.84 |
| openrouter-kimi | openrouter-kimi | audio | 35 | 0.8571 | 0.8286 | 1.543 | 141.30 |
| openrouter-kimi | openrouter-kimi | image | 35 | 0.6286 | 0.4571 | 3.571 | 412.46 |
| openrouter-kimi | openrouter-kimi | text | 35 | 0.1714 | 0.1429 | 3.743 | 299.46 |
| sol | sol | audio | 35 | 1.0000 | 0.9714 | 1.829 | 148.50 |
| sol | sol | image | 35 | 1.0000 | 0.3714 | 2.257 | 259.10 |
| sol | sol | text | 35 | 0.4000 | 0.3714 | 4.400 | 413.43 |
| terra | terra | audio | 35 | 1.0000 | 0.7714 | 1.914 | 120.59 |
| terra | terra | image | 35 | 0.9714 | 0.8857 | 3.086 | 327.06 |
| terra | terra | text | 35 | 0.5429 | 0.4000 | 5.400 | 287.19 |
