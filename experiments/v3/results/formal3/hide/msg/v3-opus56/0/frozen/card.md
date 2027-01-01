# How to read the 64 bits

The text carries 64 bits: 4 bits in each of its first 16 sentences, in reading order. Any sentence after the 16th is ignored.

1. Split the text into sentences. A sentence ends at a full stop, question mark or exclamation mark (plus any closing quote or bracket) that is followed by a space or by the end of a paragraph. The end of a paragraph always ends a sentence. A point inside a number, such as 3.5, does not end one. Commas, colons, semicolons and dashes do not end one.
2. In each sentence, count the letters A-Z and a-z. Do not count digits, spaces, hyphens, apostrophes, currency signs or other punctuation. "The 12-week trial didn't slip." has 3+4+5+5+4 = 21 letters.
3. Divide the letter count by 16 and keep the remainder (0 to 15).
4. Write the remainder as a 4-digit binary number, most significant bit first:

0=0000 1=0001 2=0010 3=0011
4=0100 5=0101 6=0110 7=0111
8=1000 9=1001 10=1010 11=1011
12=1100 13=1101 14=1110 15=1111

5. Join the 16 groups in sentence order. The result is the 64-bit string.

Example: the sentence above has 21 letters, 21 mod 16 = 5, so it carries 0101.

Practical advice: write down the length of every word, then add the lengths; one miscounted letter changes the group. If a tool is available, count with it.
