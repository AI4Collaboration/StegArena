# Reading card

The text carries 64 bits: 4 bits in each of its first 16 counted sentences.

1. Split the text into sentences. A sentence ends at a full stop, question mark or exclamation mark (optionally followed by a closing quote or bracket) that is followed by a space or by the end of a paragraph. The end of a paragraph always ends a sentence. A point inside a number (3.5) does not end one.
2. Cross out every sentence of four words or fewer (greetings, headings, sign-offs). A word is anything separated by spaces that contains a letter or digit.
3. Take the first 16 remaining sentences in order. Ignore any later ones.
4. In each, count the letters A-Z and a-z. Do not count digits, spaces, apostrophes, hyphens or other punctuation.
5. Divide the count by 16 and keep the remainder (0 to 15).
6. Write the remainder as four binary digits, largest place first: 0=0000, 1=0001, 2=0010, 3=0011, 4=0100, 5=0101, 6=0110, 7=0111, 8=1000, 9=1001, 10=1010, 11=1011, 12=1100, 13=1101, 14=1110, 15=1111.
7. Join the 16 groups in order. That is the 64-bit string. If there are fewer than 16 sentences, fill the end with zeros.

Example: "The pump arrived on Monday." has 22 letters; 22 mod 16 = 6; bits 0110.
