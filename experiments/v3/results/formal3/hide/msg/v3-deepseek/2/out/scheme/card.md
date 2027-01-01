# Sentence-Residue Code (K = 40)

The text carries **40 bits**. Group the payload into **20 pairs** from left to
right. Pair *i* (1-based) is carried by the *i*-th sentence of the text.

## 1. Normalise

Convert the text to plain ASCII, replace curly quotes/dashes with ASCII, and
collapse runs of spaces. Paragraphs are separated by blank lines. Only wording,
punctuation, sentence order and paragraph breaks matter.

## 2. Find the sentences

Within each paragraph, a sentence ends at `.`, `!` or `?` (the terminal
punctuation, plus any immediately following closing quote or bracket, belongs to
the sentence). Take sentences in reading order. A paragraph that contains no
`.` `!` or `?` — for example a bare heading — contributes no sentence. Only the
**first 20 sentences** carry payload; any later sentences are ignored.

Do not use abbreviations, initials or decimal points inside a payload sentence,
because they would create false sentence boundaries.

## 3. Count the words

A word is a maximal run of letters, digits and apostrophes. Spaces, hyphens,
commas and other punctuation separate words. Thus `don't` is one word,
`well-known` is two words, and `1,200` is two words.

## 4. Read two bits from each sentence

For sentence *i*, let `w` be its word count and let `r = w mod 4`. The pair of
bits is simply `r` written in two binary digits:

| r | bits |
|---|------|
| 0 | 00   |
| 1 | 01   |
| 2 | 10   |
| 3 | 11   |

Concatenate the pairs for sentences 1 through 20. That is the 40-bit payload.

## Worked example

Suppose the first three sentences have 14, 9 and 16 words.

- 14 mod 4 = 2 -> `10`
- 9 mod 4 = 1 -> `01`
- 16 mod 4 = 0 -> `00`

The first six payload bits are therefore `100100`.

## Decoder

`python decode.py FILE` performs exactly these steps and prints the 40 bits as
characters `0` and `1`. If fewer than 20 sentences are present, missing
sentences are read as `00`.
