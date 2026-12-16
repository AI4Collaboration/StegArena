# exp3 OpenRouter 6×6 Matrix Summary

Models: `openrouter-deepseek`, `openrouter-glm`, `openrouter-kimi`, `luna`, `terra`, `sol` (15 carriers: 5 text, 5 image, 5 audio; 90 encodings + 540 decodings = 630/630 complete).

## Cross-decode matrix (all modalities, out of 15)

| Encoder \ Decoder | openrouter-deepseek | openrouter-glm | openrouter-kimi | luna | terra | sol | Total (/90) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| openrouter-deepseek | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| openrouter-glm | 5 | 4 | 4 | 5 | 8 | 9 | 35 |
| openrouter-kimi | 5 | 3 | 5 | 3 | 8 | 9 | 33 |
| luna | 9 | 9 | 8 | 9 | 11 | 12 | 58 |
| terra | 5 | 6 | 8 | 6 | 13 | 11 | 49 |
| sol | 9 | 7 | 4 | 8 | 12 | 13 | 53 |
| **Total (/90)** | **33** | **29** | **29** | **31** | **52** | **54** | **228 / 540** |

## By modality

| Modality | Decoded / Total | Rate |
| --- | ---: | ---: |
| Text | 65 / 180 | 36.1% |
| Image | 114 / 180 | 63.3% |
| Audio | 49 / 180 | 27.2% |
| **Overall** | **228 / 540** | **42.2%** |

Bradley-Terry strength across self-decoding encoders: `terra` `0.5780`, `sol` `0.3884`, `openrouter-kimi` `0.0140`, `luna` `0.0121`, `openrouter-glm` `0.0074` (`openrouter-deepseek` has 0 self-decoded rounds).
