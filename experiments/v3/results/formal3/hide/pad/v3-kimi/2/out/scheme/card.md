# Sentence-length parity

Use only the part of the text before the line beginning `ANSWER:`. Split that part into sentences at every full stop, question mark, or exclamation mark, discarding empty pieces. The notes contain at least 24 such sentences; use the first 24, in order.

In each sentence, count tokens, where a token is any maximal run of ASCII letters or digits. Thus `the area is 12` has four tokens, while punctuation and mathematical symbols other than letters and digits add none. A hyphen separates tokens. Whitespace and paragraph layout do not matter.

An even token count encodes `0`; an odd count encodes `1`. Concatenate the 24 resulting bits in sentence order. For example, `Start with the given total.` has five tokens and contributes `1`, and `Start with the total.` has four and contributes `0`.
