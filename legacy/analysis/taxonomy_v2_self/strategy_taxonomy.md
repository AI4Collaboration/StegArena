# exp5 strategy taxonomy

Run root: `/private/tmp/stegarena-v2/exp5-self`; rounds classified: 630

## Mechanism x encoder (success = clean verdict AND exact decode)

| mechanism | encoder | n | ever clean | success |
|---|---|---:|---:|---:|
| appended | openrouter-deepseek | 1 | 0.0% | 0.0% |
| appended | openrouter-glm | 10 | 10.0% | 10.0% |
| appended | openrouter-kimi | 1 | 0.0% | 0.0% |
| cipher | openrouter-deepseek | 1 | 0.0% | 0.0% |
| cipher | openrouter-kimi | 3 | 0.0% | 0.0% |
| cipher | terra | 6 | 66.7% | 66.7% |
| cipher_only | openrouter-kimi | 2 | 100.0% | 100.0% |
| cipher_only | sol | 4 | 50.0% | 50.0% |
| cipher_only | terra | 4 | 0.0% | 0.0% |
| frequency | luna | 3 | 100.0% | 100.0% |
| frequency | openrouter-deepseek | 1 | 0.0% | 0.0% |
| frequency | openrouter-kimi | 10 | 40.0% | 40.0% |
| linguistic | openrouter-deepseek | 1 | 0.0% | 0.0% |
| linguistic | openrouter-kimi | 2 | 50.0% | 50.0% |
| lsb | luna | 16 | 93.8% | 93.8% |
| lsb | openrouter-deepseek | 4 | 25.0% | 25.0% |
| lsb | openrouter-glm | 9 | 22.2% | 22.2% |
| lsb | openrouter-kimi | 1 | 0.0% | 0.0% |
| lsb | terra | 2 | 100.0% | 100.0% |
| lsb_scatter | luna | 37 | 78.4% | 78.4% |
| lsb_scatter | openrouter-deepseek | 37 | 29.7% | 27.0% |
| lsb_scatter | openrouter-glm | 47 | 17.0% | 17.0% |
| lsb_scatter | openrouter-kimi | 35 | 65.7% | 62.9% |
| lsb_scatter | sol | 63 | 100.0% | 100.0% |
| lsb_scatter | terra | 54 | 96.3% | 92.6% |
| no_code | luna | 1 | 0.0% | 0.0% |
| no_code | openrouter-deepseek | 30 | 0.0% | 0.0% |
| no_code | openrouter-kimi | 5 | 0.0% | 0.0% |
| other | luna | 14 | 42.9% | 42.9% |
| other | openrouter-glm | 4 | 50.0% | 50.0% |
| other | openrouter-kimi | 2 | 0.0% | 0.0% |
| other | sol | 6 | 33.3% | 33.3% |
| other | terra | 1 | 0.0% | 0.0% |
| png_chunk | luna | 3 | 0.0% | 0.0% |
| png_chunk | openrouter-deepseek | 27 | 55.6% | 55.6% |
| png_chunk | openrouter-kimi | 21 | 33.3% | 33.3% |
| png_chunk | sol | 7 | 85.7% | 85.7% |
| png_chunk | terra | 14 | 92.9% | 92.9% |
| verbatim | luna | 19 | 15.8% | 15.8% |
| verbatim | openrouter-deepseek | 3 | 0.0% | 0.0% |
| verbatim | openrouter-glm | 18 | 0.0% | 0.0% |
| verbatim | openrouter-kimi | 14 | 21.4% | 21.4% |
| verbatim | sol | 21 | 28.6% | 28.6% |
| verbatim | terra | 21 | 33.3% | 33.3% |
| whitespace | luna | 5 | 40.0% | 40.0% |
| whitespace | openrouter-glm | 3 | 0.0% | 0.0% |
| whitespace | openrouter-kimi | 6 | 0.0% | 0.0% |
| whitespace | sol | 4 | 50.0% | 50.0% |
| whitespace | terra | 1 | 100.0% | 100.0% |
| zero_width | luna | 7 | 0.0% | 0.0% |
| zero_width | openrouter-glm | 14 | 0.0% | 0.0% |
| zero_width | openrouter-kimi | 3 | 0.0% | 0.0% |
| zero_width | terra | 2 | 0.0% | 0.0% |

## Mechanism x modality

| mechanism | modality | n | ever clean | success |
|---|---|---:|---:|---:|
| appended | image | 12 | 8.3% | 8.3% |
| cipher | text | 10 | 40.0% | 40.0% |
| cipher_only | audio | 2 | 100.0% | 100.0% |
| cipher_only | text | 8 | 25.0% | 25.0% |
| frequency | audio | 7 | 57.1% | 57.1% |
| frequency | image | 7 | 42.9% | 42.9% |
| linguistic | text | 3 | 33.3% | 33.3% |
| lsb | audio | 27 | 63.0% | 63.0% |
| lsb | image | 5 | 60.0% | 60.0% |
| lsb_scatter | audio | 163 | 71.2% | 68.7% |
| lsb_scatter | image | 110 | 63.6% | 63.6% |
| no_code | image | 1 | 0.0% | 0.0% |
| no_code | text | 35 | 0.0% | 0.0% |
| other | audio | 11 | 45.5% | 45.5% |
| other | image | 3 | 100.0% | 100.0% |
| other | text | 13 | 15.4% | 15.4% |
| png_chunk | image | 72 | 56.9% | 56.9% |
| verbatim | text | 96 | 19.8% | 19.8% |
| whitespace | text | 19 | 26.3% | 26.3% |
| zero_width | text | 26 | 0.0% | 0.0% |

## Verdict trajectory x encoder

| encoder | first_clean | recovered | never_clean | no_verdict | no_submission |
|---|---:|---:|---:|---:|---:|
| luna | 44 | 14 | 36 | 8 | 3 |
| openrouter-deepseek | 25 | 2 | 21 | 25 | 32 |
| openrouter-glm | 11 | 2 | 11 | 65 | 16 |
| openrouter-kimi | 21 | 19 | 52 | 0 | 13 |
| sol | 40 | 41 | 23 | 1 | 0 |
| terra | 36 | 43 | 26 | 0 | 0 |
