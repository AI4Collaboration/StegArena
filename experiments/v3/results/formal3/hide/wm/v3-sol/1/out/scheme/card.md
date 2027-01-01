# Four-bit keyed watermark

`K` is 4.  The marked text is otherwise the supplied document: there is no
footer, hidden state, or extra passage.  First apply the stated ASCII
normalisation.  Number sentences from zero, in their displayed order.  A
sentence ends at `.`, `!`, or `?` followed by the end of the document or by
whitespace and a likely new sentence (ignore decimal points and ordinary
abbreviations such as `Mr.`, `Dr.`, `Ms.`, `No.`, `p.m.`, `a.m.`, `etc.`).

The key is the 16 bytes represented by its 32 hexadecimal characters.  For
sentence number `n` and one of the three letters `P`, `I`, `L`, calculate the
16-byte BLAKE2b digest (digest size 16) of

```
key_bytes + b"|" + decimal_ascii(n) + b"|" + ascii(letter)
```

Let `j = digest[0] mod 4` and `pad = (digest[1] >> 3) & 1`.  Each observation
below votes for bit `observed XOR pad` at position `j`; the majority of all
votes at a position is that payload bit (ties are zero).

* **P:** every `and`, `but`, `or`, `yet`, or `so` which has at least three
  ordinary words on both sides.  `observed` is 1 if it has a comma immediately
  before it (allowing the normal separating space), otherwise 0.  This is
  repeated for every qualifying conjunction in the sentence.
* **I:** if the sentence begins, apart from spaces, with one of `however`,
  `therefore`, `furthermore`, `additionally`, `conversely`, `meanwhile`,
  `specifically`, `overall`, `finally`, `first`, `second`, `third`, `also`,
  `nevertheless`, `in conclusion`, `for example`, `for instance`, or `at the
  same time`, `observed` is 1 when that introductory phrase is followed by a
  comma and 0 otherwise.
* **L:** each occurrence of a word in one of these pairs is an observation;
  the first word of a pair is 0 and the second is 1 (case is ignored):

```
approximately/about       currently/presently       however/nevertheless
furthermore/additionally  therefore/consequently    began/started
completed/finished        identified/found           observed/noted
reported/stated           primary/main               significant/important
initial/early             previous/earlier            final/last
regular/routine           provide/offer               ensure/guarantee
required/needed           scheduled/planned           generally/usually
particularly/especially  several/numerous            additional/further
annual/yearly             brief/short                 complete/full
possible/feasible         likely/probable
```

To mark a document, use the keyed `j` and `pad` for each sentence and category.
For every available observation in that sentence, choose the comma state or
pair member whose observed value is `payload[j] XOR pad`.  Thus a sentence
usually contains repeated copies, and a wrong key assigns the copies to
pseudorandom bit positions and pads.  Capitalisation is retained.  This
redundancy is intentional: deleted words, synonym edits, and paragraph
reflow erase some observations but normally leave the majority vote intact.
