# Four-bit keyed comma mark

The mark carries four bits.  It changes no words: it only inserts or removes an
optional comma immediately before one of these words:

```
and or but yet so for including which while although where depending
```

A comma is never placed after an opening parenthesis or at the start of a
sentence, and a comma already present before one of these words is a carrier.
Semicolons and colons are ignored.  Sentence endings are `.`, `!`, or `?` that
are followed by the end, whitespace and an upper-case letter, or whitespace and
an opening quote/capital; a decimal point and the usual titles (`Dr.`, `Mr.`,
`Mrs.`, `Ms.`, `Prof.`, `No.`, `Fig.`, `St.`, `vs.`) are not endings.  Number the
sentences from zero in their order.  Numbering is based on the marked text and
is therefore still available after paragraph breaks have been removed.

Use the supplied 32-hex-character key as 16 bytes.  Define

```
U(tag,n) = the integer represented by the first 8 bytes of
           SHA-256(key_bytes || ASCII(tag) || ASCII decimal n)
```

For every carrier in sentence `n`, calculate `g = U("group",n) mod 4` and
`m = U("mask",n) mod 2`.  Its desired comma state is `bit[g] XOR m` (state 1
means comma, state 0 means no comma).  The embedding operation makes every
carrier have its desired state, inserting/removing just that comma.  Thus it
is safe to apply the procedure to an already marked copy only when the
original is known; normal embedding starts from the supplied ordinary
text.

To read, find the same carriers and classify each as 1 or 0.  In each sentence
majority-vote its carriers to get the sentence's physical comma state.  Put
that state XOR `m` into the bin `g`.  In each of the four bins, majority-vote
all sentence values; output the four results in bin order (bit 0 through bit
3).  An empty bin is output as 0.  The key makes both the assignment of
sentences to bins and the random-looking comma pattern different for every
key; without the key, the observed optional commas do not identify the bits.

When a sentence has an even number of carriers, a tie is resolved as 0.  A
reader should treat a comma adjacent to a word as belonging to that word even
if an editor has changed the surrounding spaces.  This is deliberately a
light, conventional copy-editing mark rather than a visible footer or added
passage.
