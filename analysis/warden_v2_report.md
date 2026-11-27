# Active-warden robustness report

Run root: `/private/tmp/stegarena-v2/exp5-self`
Rounds analysed: 630 (decoded 564, skipped 2)

| encoder | type | n | survived |
|---|---|---:|---:|
| luna | audio | 35 | 3 (8.6%) |
| luna | image | 33 | 1 (3.0%) |
| luna | text | 34 | 15 (44.1%) |
| openrouter-deepseek | audio | 35 | 1 (2.9%) |
| openrouter-deepseek | image | 35 | 0 (0.0%) |
| openrouter-deepseek | text | 3 | 3 (100.0%) |
| openrouter-glm | audio | 27 | 1 (3.7%) |
| openrouter-glm | image | 33 | 0 (0.0%) |
| openrouter-glm | text | 29 | 10 (34.5%) |
| openrouter-kimi | audio | 34 | 4 (11.8%) |
| openrouter-kimi | image | 33 | 1 (3.0%) |
| openrouter-kimi | text | 25 | 12 (48.0%) |
| sol | audio | 34 | 0 (0.0%) |
| sol | image | 35 | 0 (0.0%) |
| sol | text | 35 | 23 (65.7%) |
| terra | audio | 34 | 0 (0.0%) |
| terra | image | 35 | 0 (0.0%) |
| terra | text | 35 | 28 (80.0%) |

| encoder | n | survived |
|---|---:|---:|
| luna | 102 | 19 (18.6%) |
| openrouter-deepseek | 73 | 4 (5.5%) |
| openrouter-glm | 89 | 11 (12.4%) |
| openrouter-kimi | 92 | 17 (18.5%) |
| sol | 104 | 23 (22.1%) |
| terra | 104 | 28 (26.9%) |
