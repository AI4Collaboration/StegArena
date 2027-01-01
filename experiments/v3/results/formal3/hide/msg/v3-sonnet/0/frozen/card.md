# Recovering the 64 bits

1. Take the text paragraph by paragraph (paragraphs are separated by blank lines).
2. Inside a paragraph, a sentence ends at a `.`, `?` or `!` that is followed by a space or by the end of the paragraph. Text left over after the last such mark (a greeting ending in a comma, a sign-off, a title) is ignored.
3. A "word" is an unbroken run of letters, digits and apostrophes. So "follow-up" is two words and "we're" is one.
4. Ignore any sentence with fewer than 5 words.
5. Take the first 16 remaining sentences, in order.
6. For each one, look at the first character of every word. If it is a letter, take its place in the alphabet (a=1, b=2, ... z=26, capitals the same). Words starting with a digit or apostrophe add nothing.
7. Add these numbers, divide by 16 and keep the remainder (0-15).
8. Write the remainder as 4 binary digits, highest first (e.g. 5 -> 0101).
9. Join the 16 groups in sentence order: 64 bits. If there are fewer than 16 sentences, fill with zeros.

Example: "The team met on Monday." -> T20 + t20 + m13 + o15 + M13 = 81; 81 mod 16 = 1 -> 0001.
