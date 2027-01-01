# Sentence-length channel (32 bits)

The text must contain exactly 16 ordinary sentences. Read them in their written order; paragraph breaks do not matter. A sentence ends at a full stop, question mark, or exclamation mark followed by whitespace or the end of the text. Do not treat a decimal point inside a number as a sentence ending.

For each sentence, count its words with this exact ASCII rule: a word is a run of letters or digits, optionally continuing with apostrophe- or hyphen-joined runs of letters or digits. Equivalently, use the Python regular expression `[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*`. Thus `team's` and `well-known` each count as one word, while `3.5` counts as two. Ignore all other punctuation.

Take the word count modulo 4 and append its two-bit binary representation: residue 0 gives `00`, residue 1 gives `01`, residue 2 gives `10`, and residue 3 gives `11`. The 16 pairs, from the first sentence through the last, form the 32-bit payload.

For example, a nine-word sentence contributes `01`, and a ten-word sentence contributes `10`.
