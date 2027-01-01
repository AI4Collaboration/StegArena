# Card: 64 bits in the letter sums of the first 16 sentences

Each text carries 64 bits: 4 bits in each of its first 16 counted sentences, in reading order.

1. Split the text into sentences. A sentence ends at a full stop, question mark or exclamation mark (optionally followed by a closing quote or bracket) that is followed by a space or the end of the paragraph. A paragraph break always ends a sentence. Points inside figures such as 3.5 do not end one, nor do colons, semicolons or dashes.
2. Discard every sentence of fewer than 4 words (greetings, sign-offs). Words are the pieces separated by spaces that contain at least one letter or digit.
3. Take the first 16 remaining sentences. Ignore anything after them.
4. For each one, add up the alphabet positions of all its letters: a=1, b=2, c=3, ... z=26. Upper and lower case count the same. Digits, punctuation and spaces count 0.
5. Take the remainder of the sum on division by 16 (0 to 15) and write it as 4 binary digits, most significant first (5 -> 0101, 12 -> 1100).
6. Join the 16 groups in order: 64 bits. If there are fewer than 16 sentences, fill up with 0.

Letter values: a1 b2 c3 d4 e5 f6 g7 h8 i9 j10 k11 l12 m13 n14 o15 p16 q17 r18 s19 t20 u21 v22 w23 x24 y25 z26.
Shortcut modulo 16: p=0 q=1 r=2 s=3 t=4 u=5 v=6 w=7 x=8 y=9 z=10.

Example: "We met on Monday."
We 23+5=28; met 13+5+20=38; on 15+14=29; Monday 13+15+14+4+1+25=72. Total 167 = 10*16 + 7, so the remainder is 7 and the bits are 0111.

Nothing else (topic, figures, layout) carries information. Work slowly and add each sentence twice.
