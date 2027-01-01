# Sentence-length base-4 card

This text carries 48 bits. Split the text into sentences at each `.`, `!`, or `?`
that ends a sentence. For each of the first 24 sentences, count its words with
the Python expression `re.findall(r"[A-Za-z0-9']+", sentence)`. The number of
words modulo 4 is one base-4 symbol:

| word count mod 4 | bits |
|---|---|
| 0 | 00 |
| 1 | 01 |
| 2 | 10 |
| 3 | 11 |

Write the 24 two-bit symbols in sentence order. Their concatenation is the
48-bit payload. Extra sentences after the first 24 are ignored. Count words in
the normalized text, so hyphenated forms count as separate tokens and
contractions count as one token. Punctuation and paragraph breaks do not affect
the count.

Example: if the first three sentences have 10, 7, and 12 words, their residues
are 2, 3, 0 and the first six bits are `10 11 00` = `101100`.
