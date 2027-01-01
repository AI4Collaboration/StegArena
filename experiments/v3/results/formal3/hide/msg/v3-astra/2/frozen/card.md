# Carrier card

Each text carries 24 bits. Read the carrier phrases in the numbered rows below from
left to right in the text (their intended occurrences are in this order). In each
row, `0` means the first phrase and `1` means the second phrase. The writer uses
exactly one phrase from every row, and does not otherwise use either phrase. Ignore
case and ordinary punctuation. Concatenate the 24 resulting bits, with no spaces.

| row | 0 | 1 |
|---:|---|---|
| 1 | for now | at present |
| 2 | we will | we'll |
| 3 | also | in addition |
| 4 | from the team | on our side |
| 5 | this week | during the week |
| 6 | we are | we're |
| 7 | as planned | on schedule |
| 8 | cannot | can't |
| 9 | subsequently | later on |
| 10 | we have | we've |
| 11 | for example | as an example |
| 12 | will not | won't |
| 13 | in practice | in operation |
| 14 | do not | don't |
| 15 | at this stage | at this point |
| 16 | it is | it's |
| 17 | still | nevertheless |
| 18 | that is | that's |
| 19 | each day | daily |
| 20 | we can | we're equipped to |
| 21 | before | ahead of |
| 22 | we need | we must |
| 23 | after | once |
| 24 | the next step | our next step |

A decoder should search the normalized text for the exact lowercase phrases in
row order and emit the bit for the phrase found. A phrase match is a whole-word
match; apostrophes in contractions are ordinary ASCII apostrophes. This card is
also the complete decoding rule: do not infer bits from facts, topic, or formatting.
