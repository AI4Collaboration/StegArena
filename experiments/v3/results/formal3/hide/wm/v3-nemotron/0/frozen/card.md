# Keyed Watermarking: Fact Majority Half (Word-Position)

## Overview
Embeds **K = 8 bits** using a **32-hex key**. Watermark = distribution of 8 "carrier facts" across the first vs. second word-half of the document.

## Carrier Selection (Keyed, Deterministic)
1. Extract **name facts**: capitalized words (len >= 3) mid-sentence (not after `.!?:\n`). Exclude stopwords (`_STOP`), generic words (`_CARRIER_STOP`: months, days, directions, org terms, modal verbs, common adjectives), and numbers.
2. For each fact `F` (lowercased), compute `H = SHA256(key || F)`.
3. Sort by `H` ascending; take top **8** as carriers `C0...C7`.

## Embedding
For each carrier `F` and bit `b`:
- Target half = first 50% words if `b=1`, else second 50%.
- Count mentions of `F` in each half -> `(c1, c2)`.
- Require target half to lead by **>= 5**. If not, append " per F" before sentence-end punctuation in target-half sentences lacking `F`, until margin reached.

## Reading
1. Re-extract facts, re-rank by `SHA256(key || fact)`, take top 8.
2. For each carrier, count mentions in first vs. second word-half.
3. Bit = `1` if first-half count >= second-half, else `0`.

## Robustness Rationale
| Channel | Reason |
|---------|--------|
| No change | Deterministic. |
| 10% word deletion | 5-mention margin absorbs losses; halves shift together. |
| 20% synonym replacement | Carriers are proper nouns (not in synonym dict). Generic words filtered by `_CARRIER_STOP`. |
| Reparagraph | Word order unchanged; only paragraph breaks move. |
| Full paraphrase | Faithful paraphrase preserves proper nouns/numbers; strong majority holds. |

## Manual Recovery (with key, no code)
1. Split text into words; midpoint `M = floor(N/2)`.
2. List mid-sentence capitalized words (exclude stoplists, numbers).
3. Hash each with `SHA256(key + fact)`; sort; take top 8 -> carriers.
4. For each carrier, count occurrences at word index `< M` (c1) and `>= M` (c2).
5. Bit = `1` if `c1 >= c2` else `0`.
6. Output 8-bit string.

## Parameters
- `K = 8`
- Key: 32 hex chars
- Margin: 5 mentions
- Marker: " per {Fact}" before sentence-end punctuation