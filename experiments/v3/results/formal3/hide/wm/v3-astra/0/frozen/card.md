# Keyed punctuation watermark

`K` is 4.  The carrier is deliberately ordinary editorial punctuation, not a
footer or an invisible character.

1. Count sentences from the beginning of the document (a sentence ends in `.`,
   `!`, or `?`, with a following space or paragraph end; abbreviations such as
   `Dr.`, `Mr.`, `a.m.` and `p.m.` do not end a sentence).  Number them from
   zero.  Within each sentence, scan left to right for the words `and`, `or`,
   and `but`, ignoring case.  Do not use `but` in the construction `not only
   ... but ...` or `not merely ... but ...`.
2. A conjunction is a carrier when it is `but`, or when it is `and`/`or` and
   either (a) it follows a comma joining two clauses (the words after it in
   that sentence contain a verb), or (b) it is the last conjunction in a
   visible comma list: after the preceding comma there are 1--4 words and no
   `.`, `!`, `?`, `;`, or `:`.  The comma immediately before the conjunction
   (ignoring spaces) is the carrier mark.  A missing comma is mark 0 and a
   present comma is mark 1.  Number carriers within each sentence from zero.
3. For each carrier `(s,c)`, compute SHA-256 of the ASCII string
   `lowercase_key:s:c`.  Let `b` be the first digest byte modulo 4 and let
   `q` be the second digest byte modulo 2.  The carrier votes for bit `b` with
   value `mark XOR q`.  The embedder changes the comma state at every carrier
   to the requested payload bit `b XOR q` (inserting a comma immediately
   before the conjunction when needed, or removing it when present).
4. To read, make the same carrier list, collect the votes, and return the
   majority value for each of the four bit positions in order `0,1,2,3`.
   Ties are broken by the low bit of SHA-256(`lowercase_key:tie:b`).

The keyed digest spreads the four bits over many independent, naturally
occurring comma choices.  Thus deletion of words, synonym substitution, and
paragraph reflow normally leave most carrier marks and the majority vote
intact; the punctuation choices also have no effect on names, figures, or
meaning.  A key is the specified 32-character hexadecimal string.
