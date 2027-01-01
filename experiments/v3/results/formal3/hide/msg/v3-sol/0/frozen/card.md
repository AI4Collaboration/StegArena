# Sentence-length parity card

This scheme carries 16 bits. Normalize the text first. Read sentences from left to right, where a sentence is the shortest consecutive passage ending in `.`, `?`, or `!`; a run of such ending marks belongs to the same sentence. Use the first 16 sentences. (The supplied messages are constructed so these first 16 sentence boundaries are unambiguous.)

For each of those sentences, count words as maximal consecutive runs of the ASCII letters A through Z, ignoring case. Punctuation does not count, and an apostrophe or hyphen separates two words. Write `0` if the count is even and `1` if it is odd. The sixteen resulting parity bits, in sentence order, are the payload. Do not count anything after the first 16 sentences.
