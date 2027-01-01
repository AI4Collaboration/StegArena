# Decoding card

The watermark has 12 bits. It is carried by short quantity phrases in the
marked text, e.g. "in about sixty cases", "more than thirty reports",
"fewer than seventeen samples", "exactly forty items". Every phrase has one
of four **relation concepts** and one of eight key-selected number words.
Each concept is normally placed three times; paraphrasing may change the
surface wording but should keep the relation and number.

## 1. Key table

Make the 11 pairs below, in this order:

```
(13,thirteen) (17,seventeen) (19,nineteen) (20,twenty) (30,thirty)
(40,forty) (50,fifty) (60,sixty) (70,seventy) (80,eighty) (90,ninety)
```

For a salt string `s`, compute
`SHA256(("wm-v1|" + key + "|" + s).encode("utf-8")).digest()`, interpret it
as one big-endian integer, and use it to seed Python's
`random.Random(seed)`.

Using the generator seeded for salt `values`, first shuffle the 11 pairs and
keep the first 8. Then shuffle `perm = [0,1,2,3,4,5,6,7]` with the same
generator (do not reseed). For `i = 0..7`, let `symbol = perm[i]`; record

```
word[symbol]  = the number word of kept pair i
value[symbol] = its numeric value
```

This is the only key-dependent table. Words/values not in the eight are
ignored.

## 2. Relation concepts

A phrase belongs to concept 0, 1, 2 or 3 according to these synonyms
(case-insensitive). Multi-word synonyms are matched as word sequences.

- **0 (approximate):** about, around, approximately, roughly, close to,
  an estimated, estimated, or so, more or less.
- **1 (greater):** more than, over, above, exceeding, in excess of,
  greater than, or more, at least, no less than, not less than, minimum of.
- **2 (fewer):** fewer than, less than, under, below, shy of, or fewer,
  or less, at most, no more than, maximum of, up to.
- **3 (exact):** exactly, precisely, just, only, specifically.

The relation is usually immediately before the number ("about sixty") but
may follow it ("sixty cases or fewer"). Look ahead up to six words for the
number, stopping at `.` `!` `?`; do the same forward search from each number
to find a following relation.

A number is either Arabic digits (commas may be removed) or an English
number 0-99, allowing compounds such as "sixty-three" or "sixty three".
Keep only numbers equal to one of the eight key values. For each concept,
count which key symbols occur there. Repeated occurrences are copies of the
same symbol.

## 3. Recover the bits

We now have, for each of the four concepts, a set of observed symbols
(possibly empty, possibly with several copies). Choose four symbols
`d0,d1,d2,d3` from `0..7` as follows: try all `8^4 = 4096` possibilities and
score each one. For concept `c`, add

- `1.25` if nothing was observed for that concept;
- `-0.01 * min(count,3)` if the chosen symbol was observed there (count is
  how many times);
- `1.0` otherwise.

Take the combination with the smallest cost. This is a nearest-codeword
choice: extra copies lower the score slightly, missing concepts count as
erasures, and a disagreeing observation costs one mismatch. In the normal
case the three copies agree and the choice is unique.

Finally write `d0`, `d1`, `d2`, `d3` as four 3-bit binary numbers and
concatenate them in that order. The 12 resulting characters are the payload
(first three bits from `d0`, etc.).

If there are no matching phrases at all, the text does not contain this
key's mark; a decoder may return any 12 bits (the reference implementation
returns key-derived pseudo-random bits).
