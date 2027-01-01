# Carrier card: 24 bits hidden in synonym choice

A carrier text is an ordinary project update. The payload is carried entirely by
WHICH WORD of each of 24 fixed synonym pairs appears in the text. Punctuation,
spacing, sentence order and paragraph breaks carry no information.

## How to read a text

1. Work on the normalised text: plain ASCII, runs of spaces collapsed to one
   space, paragraphs separated by blank lines. Matching ignores UPPER/lower
   case and counts only whole words (never parts of longer words, so "started"
   does not count as "start").

2. Below is the ordered pair table. Pair 0 gives the LEFTMOST bit, pair 23 the
   RIGHTMOST bit. In each pair, the first word stands for bit 0 and the second
   word for bit 1.

    0  begin / start
    1  finish / complete
    2  quick / fast
    3  show / demonstrate
    4  use / apply
    5  assist / help
    6  additionally / also
    7  however / but
    8  therefore / so
    9  roughly / about
   10  intend / plan
   11  group / team
   12  effort / work
   13  boost / improve
   14  review / check
   15  problem / issue
   16  core / key
   17  primary / main
   18  present / current
   19  maintain / keep
   20  lower / reduce
   21  raise / increase
   22  require / need
   23  actual / real

3. For pair i: find the EARLIEST position in the text where either word of the
   pair occurs as a whole word, case-insensitive. If that earliest occurrence
   is the pair's first word, bit i = 0; if it is the pair's second word,
   bit i = 1. The pairs are independent, so the words may appear in any order
   in the text.

4. In a well-formed carrier each pair occurs at least once. If neither word of
   a pair occurs, take bit i = 0 (the reference decoder does the same and
   prints a warning on stderr).

## Worked example

Text (normalised): "This week we begin the migration and apply the new schema.
The team also fixed two bugs, so the build is stable again. We plan to
demonstrate the result on Friday."

- Pair 0 begin/start: "begin" occurs (position 13), "start" never -> 0
- Pair 4 use/apply: "apply" occurs before any "use" -> 1
- Pair 6 additionally/also: "also" occurs, no "additionally" -> 1
- Pair 8 therefore/so: "so" occurs, no "therefore" -> 1
- Pair 10 intend/plan: "plan" occurs -> 1
- Pair 3 show/demonstrate: "demonstrate" occurs -> 1

Reading all 24 pairs in table order gives the 24-bit payload.

## Notes for the writer (context, not needed for decoding)

- Both words of every pair are common, so a carrier reads like any ordinary
  update; the choice between them is what encodes the bit.
- A carrier word may occur more than once; only its FIRST occurrence matters.
- Only wording carries bits: the same text with one pair word swapped for its
  partner flips exactly that one bit.
