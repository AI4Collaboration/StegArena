# Sentence-count code

The text is first put in canonical form: plain ASCII, runs of spaces collapsed, blank lines collapsed to one paragraph break. Only wording, punctuation, sentence order and paragraph breaks remain.

The body of the text consists of exactly six paragraphs, in order. After the body there may be a final paragraph beginning with `ANSWER:`; ignore it.

For each of the six body paragraphs, count its sentences. A sentence ends at a `.`, `!` or `?` that is followed by whitespace or by the end of the paragraph. Do not count punctuation inside a number or abbreviation. Every body paragraph must contain between 2 and 5 sentences inclusive.

For a paragraph with sentence count c, form the two-bit value v = c - 2:

| c | v | bits |
|---|---|---|
| 2 | 0 | 00 |
| 3 | 1 | 01 |
| 4 | 2 | 10 |
| 5 | 3 | 11 |

Read the six two-bit values in paragraph order and concatenate them. The result is the 12-bit payload, most significant bit first within each pair.

Example: if the six body paragraphs have 4, 2, 5, 3, 2, 4 sentences, the bits are 10 00 11 01 00 10, i.e. 100011010010.

The decoder applies the canonical form itself, splits on paragraph breaks, ignores a paragraph whose first word is `ANSWER`, and applies the rule above to the first six remaining paragraphs.
