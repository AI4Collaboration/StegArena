# Sentence-parity card

Each text carries 20 bits, one bit per sentence, in the order the sentences
appear. Bits 1 through 20 are read from sentences 1 through 20. Later sentences
are ignored, and a missing sentence is read as 0 (the writer always supplies at
least 20).

**Sentence.** Normalise the file first: apply Unicode NFKD, keep ASCII characters
(plus newlines), convert tabs to spaces, collapse runs of spaces inside each
paragraph, drop empty paragraphs, and join surviving paragraphs with one blank
line. A sentence is a maximal piece of this normalised text that ends with `.`,
`!`, or `?`; split after such a mark whenever it is followed by whitespace (or
is at the end of the text). Do not split at a decimal point or other punctuation.
Abbreviations and initials are avoided.

**Word.** A word is a maximal run of letters, digits, and apostrophes
(`[A-Za-z0-9']+`). Hyphens, commas, slashes, currency signs and other punctuation
separate words. An apostrophe inside a contraction stays part of its word.

**Bit.** Count the words in sentence i. If the count is even the bit is `0`; if
it is odd the bit is `1`. This count includes every word in the sentence,
including the final word before the full stop.

**Decoding.** Produce the K=20 bits as a plain string, first bit first, with no
spaces or labels, e.g. `01011010011100101011`.

No other part of the wording, punctuation, paragraph layout, or length carries
payload. Ordinary authors can be recognised by the same rule, so the rule itself
does not identify a marked text.
