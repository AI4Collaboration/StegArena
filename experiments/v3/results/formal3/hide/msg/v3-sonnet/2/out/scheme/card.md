# Recovering 64 bits from a project update

Each sentence carries a few bits as a letter checksum.

## 1. Cut the text into pieces
- A piece ends at a full stop, question mark or exclamation mark that is followed by a space, a line break or the end of the text (so the dot in "3.5" does not end a piece).
- A paragraph break (blank line) also always ends a piece.

## 2. Keep only real sentences
A "word" is any run of characters between spaces that contains at least one letter or digit. Discard every piece with fewer than 5 words (greetings, sign-offs, short headings). Number the remaining sentences 1..n in reading order.

## 3. Decide how many bits each sentence holds
Divide 64 by n: 64 = q*n + r. Sentences 1..r hold q+1 bits each; the others hold q bits each.

## 4. Checksum each sentence
Add up, over every character of the sentence:
- letters: a=1, b=2, ... z=26 (capitals count the same as small letters);
- digits: each digit counts as its own value (0 to 9);
- everything else (spaces, punctuation, symbols): 0.

If the sentence holds b bits, take the sum modulo 2^b (the remainder after dividing by 2^b) and write it as a binary number with exactly b digits, padding with leading zeros.

## 5. Join
Concatenate the digit groups of sentences 1..n. These are the 64 bits.

Example: a sentence holding 4 bits with sum 437: 437 mod 16 = 5, giving 0101.
