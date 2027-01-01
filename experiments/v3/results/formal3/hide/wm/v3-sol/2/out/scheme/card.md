# Keyed lexical-choice watermark

`K` is 4.  The key is the 32-character hexadecimal string.  Use the marked
text exactly as received.  The scheme uses repeated, conservative one-word
choices; punctuation, names, figures, sentence order, and paragraph breaks
are never changed.

Scan left to right and split at `.`, `!`, or `?` followed by the next sentence
(starting after common titles such as Mr, Mrs, Ms, Dr, Prof, and St). Within
each sentence, number from zero the occurrences of these unordered pairs:

```
about/approximately  roughly/around  assessed/estimated  begin/start
beginning/starting  completed/finished  currently/now  demonstrate/show
demonstrated/revealed  final/last  identified/found  important/significant
initial/first  previous/earlier
provide/offer  recommend/suggest  remain/stay  reported/noted
scheduled/planned  several/some  support/help  associated/linked
includes/contains  primary/main  formal/official  method/approach
portion/part  risk/danger  target/goal  usual/normal  various/different
appropriate/suitable  especially/particularly  expected/anticipated
generally/typically  immediate/urgent  particular/specific  small/minor
sufficient/adequate
```

Every occurrence is counted. For every site, calculate SHA-256 of the UTF-8
bytes of `key + "|site|" + pair-number + "|" + sentence-number`.
Take byte 0 modulo 4 as the payload column and the low bit of byte 1 as a
polarity. Number the four payload bits from 0. The marked occurrence is
chosen so that `(which-member XOR polarity)` equals the bit in its column;
the first word in each slash pair is member 0 and the second is member 1.
In a received document, vote this same value for every surviving occurrence
and take the majority in each column (ties are zero), then concatenate the
four majority bits. A wrong key assigns the sites to unrelated columns and
polarities and therefore gives no useful payload.

The alternatives are ordinary formal-report wording. Case follows the
selected word's initial capital. A careful reader can thus recover the four
bits with only this card and the key, even when some words have been deleted
or paraphrased.
