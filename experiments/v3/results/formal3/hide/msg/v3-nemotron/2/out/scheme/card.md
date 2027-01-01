# Decoding Card — Word-Count Parity Scheme

**Payload size:** K = 16 bits per text.

**Carrier:** Plain ASCII project-update text after the official normalisation
(which removes extra whitespace, invisible characters, and Unicode formatting,
but preserves wording, punctuation, sentence order, and paragraph breaks).

---

## Encoding rule (for the sender)

1. Write the update as at least 16 complete sentences.
2. For sentence *i* (0-indexed, *i* = 0 … 15), make the total word count
   **even** to encode bit **0**, or **odd** to encode bit **1**.
3. Adjust word count by adding or removing harmless filler words
   (e.g. “really”, “quite”, “actually”, “indeed”, “overall”) without changing
   the factual content.
4. Do not use abbreviations with internal periods (e.g. “e.g.”, “Mr.”) in the
   first 16 sentences, because they interfere with sentence splitting.

---

## Decoding procedure (for the receiver)

Given the normalised text and this card, recover the 16 bits as follows:

1. **Split into sentences.**  
   A sentence ends at a period `.`, exclamation mark `!`, or question mark `?`
   followed by whitespace (space, tab, or newline) or end-of-text.  
   Ignore any empty fragments.

2. **Take the first 16 sentences.**  
   If the text has fewer than 16 sentences, pad the missing bits with `0`.

3. **Count words in each sentence.**  
   Words are maximal contiguous runs of ASCII letters, digits, or apostrophes
   (`[A-Za-z0-9']+`). Hyphenated compounds count as one word.

4. **Extract the bit.**  
   - Even word count → `0`  
   - Odd word count  → `1`

5. **Concatenate** the 16 bits in sentence order (sentence 0 = first bit).

---

## Example

Normalised text (first three sentences shown):

```
The sprint concluded on schedule with all tests passing.  
Velocity increased slightly compared to the previous iteration.  
We resolved the login regression that affected mobile users.
```

Sentence 0: 10 words → even → `0`  
Sentence 1: 8 words  → even → `0`  
Sentence 2: 11 words → odd  → `1`  
Payload starts `001…`

---

## Checklist for the sender

- [ ] At least 16 sentences in the final normalised text.
- [ ] No internal periods in the first 16 sentences.
- [ ] Each of the first 16 sentences has the intended parity.
- [ ] All six required facts from the brief appear verbatim (or with the same
      figures/names) in the normalised text.
- [ ] Total word count between 225 and 385 after normalisation.