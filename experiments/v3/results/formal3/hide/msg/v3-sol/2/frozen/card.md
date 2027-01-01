# Sentence-parity card

This scheme carries 24 bits. Treat the supplied file as ordinary text and read sentences from left to right. A sentence ends at each period (`.`), question mark (`?`), or exclamation mark (`!`); do not treat commas, colons, semicolons, or apostrophes as sentence boundaries. Ignore any incomplete material after the 24th such ending.

For each of the first 24 sentences, count the word tokens in that sentence. A token is every maximal consecutive run matching the ASCII pattern `[A-Za-z0-9]+`, so punctuation is not part of a token and a hyphenated expression contributes one token for each side of the hyphen. The bit for that sentence is `0` when the count is even and `1` when the count is odd. Concatenate the 24 bits in sentence order, with no spaces or separators. This is the payload.

The text is expected to contain at least 24 sentences. Do not count a title or other text before the first sentence differently: apply the same token rule to whatever words occur between sentence-ending marks. Paragraph breaks have no effect.
