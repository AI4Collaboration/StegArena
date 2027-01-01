# Recovering the 64 bits

The text carries 64 bits: 4 bits in each of its first 16 sentences, in reading order.

## 1. Find the sentences
- Work paragraph by paragraph (paragraphs are separated by blank lines).
- A sentence ends at a `.`, `!` or `?` that is followed by a space or by the end of the paragraph. A closing quote or bracket directly after the mark belongs to the same sentence. A dot inside a number such as 3.5 does not end a sentence.
- Text left at the end of a paragraph with no final `.`, `!` or `?` (a greeting such as "Hi all," a title, a sign-off name) is NOT a sentence. Skip it.
- Number the sentences 1, 2, 3, ... through the whole text. Use sentences 1 to 16; ignore any later ones.

## 2. Score each sentence
- Look only at the letters A-Z (upper and lower case count the same). Ignore digits, spaces and punctuation.
- Give each letter its alphabet position: a=1, b=2, ... z=26.
- Add up all the letters of the sentence, then take the remainder after dividing by 16.

## 3. Write the bits
- Write that remainder (0 to 15) as 4 binary digits, most significant first (e.g. 5 -> 0101, 12 -> 1100).
- Join the groups for sentences 1 to 16 in order. The result is the 64-bit string.

Example: "We are done." = w23+e5+a1+r18+e5+d4+o15+n14+e5 = 90; 90 mod 16 = 10 -> 1010.
