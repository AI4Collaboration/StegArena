# Punctuation-parity watermark (20 bits)

The payload is carried only by punctuation; no words, figures, names, or sentence order need to be changed. The 20 bits are independent, one in each of 20 contiguous sentence groups. SHA-256 masking makes an incorrect key produce unrelated bits.

## Reading with the key

1. Work with the normalized ASCII text. Split it into sentence-like segments at every run of `.`, `;`, `!`, or `?`, including an immediately following single or double quote, when the run is followed by whitespace or end of text. Do **not** split after the abbreviations `dr, mr, mrs, ms, prof, ltd, no, st, vs, etc, e.g, i.e, a.m, p.m, inc, jr, sr`, or after a single-letter initial (case-insensitive). Discard whitespace-only segments, but otherwise retain all punctuation in each segment. A final non-whitespace fragment is also a segment.
2. Let `N` be the number of segments, numbered `0` through `N-1`. For payload position `g = 0,...,19`, its group contains segment indices
   `floor(g*N/20)` through `floor((g+1)*N/20)-1` inclusive.
3. Count commas and semicolons in that group. Let `p` be the count modulo 2.
4. Decode the 32 hex key characters to 16 bytes. Compute SHA-256 over those bytes followed by the ASCII byte `p` and the decimal value of `g` in ASCII (with no separator or leading zeroes). Let `m` be the low bit of the first digest byte. Payload bit `g` is `p XOR m`.

Concatenate the results in increasing `g` order. For example, group zero uses SHA256(key_bytes || `p0`). The reader requires no original document or stored state.

## Embedding outline

Use the same grouping and masks. If a group's parity is not the desired payload bit XOR its mask, change it by one. Prefer removing an optional comma before a conjunction, adding one before an explicit new subject, or toggling the comma after a single-word introductory adverb. If no such site exists, replace a suitable period at a sentence boundary with a semicolon (including before a closing quote), lowercasing a following common word where appropriate. A paragraph break removed by this join becomes a space. Closing-salutation commas provide a final fallback. These operations alter one comma/semicolon and no lexical words, so reading the marked text returns exactly the embedded payload.
