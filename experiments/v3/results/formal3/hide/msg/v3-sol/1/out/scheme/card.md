# Sentence-parity card

The payload has 32 bits. Read the text after the stated ASCII normalisation. Locate the first 16 sentences in reading order; a sentence ends at `.`, `?`, or `!`. Do not count a punctuation mark as part of a word. A word is each maximal consecutive run of ASCII letters or digits (so an apostrophe or hyphen separates words).

For each sentence, write two bits in this order:

1. `1` if the sentence contains an odd number of words, otherwise `0`.
2. `1` if the sentence contains an odd number of comma characters, otherwise `0`.

Concatenate the two bits from sentence 1, then the two from sentence 2, and so on through sentence 16. The resulting 32-character string, with no spaces, is the payload. Count words and commas only between that sentence's ending punctuation and the preceding ending punctuation; ignore anything after the 16th sentence. Paragraph breaks do not affect sentence order or counts.
