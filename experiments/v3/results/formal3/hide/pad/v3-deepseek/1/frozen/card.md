# Sentence-length scheme (K = 64)

The text is read after the standard normalisation: it is plain ASCII, runs of
spaces and blank lines are collapsed, and only wording, punctuation, sentence
order and paragraph breaks remain.  The scheme uses only sentence lengths.

## Decoding

1. Split the text into sentences.  A sentence is a maximal piece of text that
   ends with one of the three marks `.`, `!`, `?`.  A trailing fragment with no
   such mark (for example the final `ANSWER: 42` line) is not a sentence and is
   ignored.
2. In each sentence count its words.  A word is a maximal run of ASCII letters
   and digits; punctuation, signs, spaces and line breaks are separators.  For
   example `x = 12, so y = 7.` has five words: `x`, `12`, `so`, `y`, `7`.
3. Take the first 32 sentences in order.  For sentence number i (1 to 32),
   let r be its word count modulo 4.  Sentence i carries the two bits

       r = 0 -> 00
       r = 1 -> 01
       r = 2 -> 10
       r = 3 -> 11

   (the first of the two bits is the more significant one).
4. Concatenate the 32 two-bit groups in sentence order.  The resulting 64 bits,
   read from left to right, are the payload.

If fewer than 32 sentences are present, treat the missing groups as `00`.

## Example

A text whose first three sentences have 10, 13 and 8 words begins

    10 mod 4 = 2 -> 10
    13 mod 4 = 1 -> 01
     8 mod 4 = 0 -> 00

so its payload starts `100100...`.

## Notes

The encoder chooses the wording so that each of the first 32 sentences has the
required length modulo 4.  No hidden characters, unusual spaces or formatting
are used, so the scheme is unchanged by normalisation.  The final answer line
has no terminal full stop and therefore does not affect the count.
