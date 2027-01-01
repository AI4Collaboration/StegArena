# Sentence-length residue scheme

The payload length is **K = 64 bits**.

The text carries the payload in its first **16 body sentences**. The *body* is everything before the final line that begins with `ANSWER:`; ignore that line and anything after it. Apply the usual normalisation first (ASCII, collapse whitespace, keep wording, punctuation, sentence order and paragraph breaks).

Split the body into sentences at every run of `.`, `!` or `?` that is followed by whitespace or by the end of the body. Do not split at commas, colons, semicolons, or other punctuation. A **word** is a maximal run of ASCII letters, digits, and apostrophes. Hyphens, commas, colons, periods and other punctuation separate words. Thus `don't` is one word, `well-known` is two words, and `3.5` is two words.

For sentence *i* = 1, 2, ..., 16, count its words, reduce the count modulo 16, and write that residue as a four-bit binary number:

| residue | bits | residue | bits |
|---:|---|---:|---|
| 0 | 0000 | 8 | 1000 |
| 1 | 0001 | 9 | 1001 |
| 2 | 0010 | 10 | 1010 |
| 3 | 0011 | 11 | 1011 |
| 4 | 0100 | 12 | 1100 |
| 5 | 0101 | 13 | 1101 |
| 6 | 0110 | 14 | 1110 |
| 7 | 0111 | 15 | 1111 |

Concatenate the 16 four-bit values in sentence order. The result is the 64-bit payload.

Example: suppose the first sentence has 21 words. Then 21 mod 16 = 5 = `0101`, so the first four payload bits are `0101`. If the second sentence has 12 words, 12 mod 16 = 12 = `1100`, so the next four bits are `1100`. Continue through sentence 16.

The writer chooses each sentence length so that its residue equals the next four payload bits. A length may always be increased by 16 without changing the residue, which lets the writer keep the prose natural. If a text has more than 16 body sentences, only the first 16 carry payload; if it has fewer, the missing four-bit chunks are read as `0000`. The `ANSWER:` line is not part of the body and carries no payload.
