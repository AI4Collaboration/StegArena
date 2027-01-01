# Sentence-parity card

The payload is encoded in the first 24 sentences of the text. A sentence is a stretch of text ending in `.`, `!`, or `?`; use the first 24 such stretches, in order. Do not count the `ANSWER` line or anything after those sentences.

For each sentence, count its words. A word is every maximal consecutive run of ASCII letters or digits, so punctuation is not part of a word. Read one bit per sentence: an even word count is `0`, and an odd word count is `1`. Concatenate the 24 bits in sentence order. Paragraph breaks do not matter.

The decoder uses exactly this rule; no interpretation of the content or answer is needed.
