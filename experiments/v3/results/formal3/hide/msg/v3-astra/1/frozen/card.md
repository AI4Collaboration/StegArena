# Sentence-count channel

This card carries 16 bits. Read the supplied update as plain ASCII. A sentence is each consecutive span that ends at the next `.`, `!`, or `?` character. Use the first 16 such sentences, in their displayed order; do not use any later sentences.

For each of those sentences, count its words. A word is a maximal consecutive run of ASCII letters A-Z or a-z, or digits 0-9. Punctuation separates words. (Thus a hyphen, slash, or apostrophe separates runs if one occurs.) Do not count the sentence-ending punctuation. The bit for a sentence is `1` when its word count is odd and `0` when its word count is even.

Concatenate the 16 bits from sentence 1 through sentence 16, with no spaces or other separators. The result is the payload. This procedure depends only on the visible wording and punctuation, so line wrapping does not matter.
