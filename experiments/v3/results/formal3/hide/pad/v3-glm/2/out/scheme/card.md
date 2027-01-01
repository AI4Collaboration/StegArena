# Recovery card

The text carries K = 20 payload bits, one bit per synonym pair below. Pairs are
numbered 0 to 19 in the order shown. In each pair the first word encodes 0 and
the second word encodes 1.

  0. also        / additionally
  1. then        / next
  2. so          / therefore
  3. since       / because
  4. about       / around
  5. roughly     / approximately
  6. compute     / calculate
  7. check       / verify
  8. get         / obtain
  9. use         / apply
 10. find        / determine
 11. show        / demonstrate
 12. but         / however
 13. begin       / start
 14. end         / finish
 15. hence       / thus
 16. exactly     / precisely
 17. note        / observe
 18. quick       / fast
 19. finally     / lastly

## How to read the bits

1. Normalise the text: plain ASCII, every run of whitespace collapsed to one
   space, paragraphs separated by blank lines, no other invisible characters.
2. Split the normalised text into word tokens: maximal runs of the letters
   a-z (case is ignored; digits and punctuation are separators). Hyphenated
   pieces count as separate words. Inflected forms do NOT match: only the
   exact word forms listed above count ("checks" is not "check").
3. For each pair i (0..19), find the LAST token in the whole text that is one
   of the two words of that pair. If that word is the first word of the pair,
   bit i is 0; if it is the second word, bit i is 1.
   - Extra earlier occurrences of a pair's words are ignored; only the last
     occurrence of each pair matters.
   - If a pair appears with both words, the one that occurs later wins.
   - If neither word of a pair appears anywhere in the text, that pair's bit
     is 0 by default.

The 20 bits, in pair order 0, 1, ..., 19, are the payload. Example: if the
last relevant words in the text are "verify" for pair 7 and "around" for pair
4, then bit 7 = 1 and bit 4 = 1.
