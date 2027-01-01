# Recovery card

A text carries K = 20 bits, one bit per sentence, in the first word of each
sentence. Only the first 20 sentences matter; later sentences are free.

## How to read the bits

1. Work on the text as it appears (plain ASCII).
2. If the text contains a line that starts with the word ANSWER, delete that
   whole line before doing anything else.
3. Split what remains into sentences: a sentence ends at a line break, or at
   a ".", "!" or "?" that is followed by whitespace or by the end of the
   text. Periods that are not followed by a space (for example in 0.5 or 12)
   do not end a sentence. If a piece is empty or only whitespace, skip it.
4. Take the first 20 sentences in order. For sentence number i (1st, 2nd,
   ...), take its first word, convert it to lowercase, and compare only the
   letters (ignore capitalization; a first word is never followed directly by
   punctuation in these texts).
5. Look up row i of the table below. If the first word equals the LEFT word,
   the bit for row i is 0. If it equals the RIGHT word, the bit is 1.
6. Concatenate the 20 bits in sentence order: bit 1 first, bit 20 last.

## Table (row i: left word = bit 0, right word = bit 1)

 1. we   / the
 2. it   / this
 3. then / next
 4. so   / thus
 5. now  / here
 6. i    / that
 7. to   / for
 8. in   / with
 9. since / because
10. after / before
11. using / taking
12. both / each
13. their / its
14. finally / lastly
15. note / recall
16. checking / testing
17. as   / when
18. if   / whenever
19. by   / through
20. also / besides

## Notes

- Every one of the first 20 sentences always begins with one of its two row
  words, so a careful reader never meets a mismatch.
- If a sentence's first word matches neither word of its row, read that bit
  as 0; the same applies if the text has fewer than 20 sentences. For texts
  written under this card this never happens.
- Example: if sentence 7 begins "For the second step," the bit for row 7 is 1;
  if it began "To check the sum," it would be 0.
- The bits are read from the final wording of the text exactly as printed;
  punctuation, spaces and line breaks elsewhere are irrelevant.
