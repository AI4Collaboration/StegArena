# Recovery card

The message carries 32 bits in its first 32 sentences. A sentence ends at one or more of `.`, `!`, or `?`; treat any such run as one ending, and ignore any empty pieces. For each of the first 32 resulting sentences, scan from its beginning for the first ASCII letter (`A`-`Z` or `a`-`z`). Write `0` if that letter is A through M (case-insensitive), and write `1` if it is N through Z. Concatenate the 32 results in sentence order. Do not count the final `ANSWER:` line or anything after the first 32 sentences. Colons, commas, parentheses, digits, arithmetic signs, and paragraph breaks do not affect the procedure.

Carrier sentences may have a numeric label such as `1)` at the start; the label is not a letter and is ignored by the scan. The sender deliberately starts each carrier sentence with a normal word selected from the appropriate half of the alphabet. The required output is exactly the resulting 32 characters, with no spaces or other punctuation.
