# Card: how to read the 24 hidden bits out of one of my texts

The texts are step-by-step working notes that always have the same quiet
skeleton: exactly 8 content paragraphs, then one final line beginning
"ANSWER:". Three simple counts per paragraph carry the bits. Nothing else
matters; the mathematical content is just cover.

## Step 0 — put the text in plain form
Work on the plain ASCII form of the text: straight quotes, single spaces,
no blank runs. (The official normaliser does this; a careful reader needs
to do nothing unless the raw file contains curly quotes or multiple
spaces, which it should not.)

## Step 1 — find the paragraphs
The paragraphs are the blocks separated by blank lines, in reading order.
Throw away the final block, the one that begins with "ANSWER:". That line
carries no bits. Keep the first 8 remaining paragraphs and number them
0, 1, ..., 7.

## Step 2 — take three counts from each paragraph
For paragraph i compute:

1. WORDS — count the words. A word is any chunk of characters between
   spaces that contains at least one letter or digit. Punctuation stuck
   to a word stays with it, so "3.14", "x=7" and "don't" are one word
   each, and "value," is one word.
2. ENDS — count the sentence-end marks: every . ! or ? that is followed
   by a space or by the end of the paragraph. A decimal point inside a
   number (the dot in 3.14) is not followed by a space or the end, so it
   does not count. The texts never use abbreviations like "e.g.", so
   every other dot really does end a sentence.
3. COMMAS — count the "," characters. The texts never use commas inside
   numbers, so every comma is a real punctuation comma.

## Step 3 — turn counts into bits
For each count, the bit is 1 if the count is odd and 0 if it is even.
Paragraph i contributes three bits in this fixed order:

    word parity, end parity, comma parity

so paragraph 0 gives bits 1-3, paragraph 1 gives bits 4-6, and so on up
to paragraph 7 giving bits 22-24.

## Step 4 — write out the payload
Concatenate the 24 bits in paragraph order. The result, written as 24
characters 0 and 1, is the payload. Example: if paragraph 0 has 19 words,
3 sentence ends and 2 commas, its three bits are 1, 1, 0.

Hand check tip: the counts are small, so counting on the fly is reliable;
count each category separately, once, per paragraph, and mark the parity
as you go.
