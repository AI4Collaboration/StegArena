# Decoding card

The payload is 60 bits, carried by the first 20 sentences in order. Each sentence carries three bits.

1. Work with the normalised plain text. Ignore paragraph breaks and all punctuation when counting words, except that sentence endings delimit sentences.
2. A sentence ends at a `.`, `!`, or `?` followed by whitespace (or at the end of the text). Thus a decimal point inside a number is not a sentence ending. The messages contain no headings or abbreviations that could be mistaken for sentences.
3. In each sentence, count every maximal run of ASCII letters or digits as one word. An apostrophe or hyphen joining two such runs is part of that same word, so `don't` and `well-known` each count as one. Other punctuation is irrelevant.
4. Reduce the sentence's word count modulo 8. Convert the remainder, from 0 through 7, to exactly three binary digits: 0=`000`, 1=`001`, 2=`010`, 3=`011`, 4=`100`, 5=`101`, 6=`110`, 7=`111`.
5. Concatenate the 20 three-digit groups in sentence order. The result is the 60-bit payload.

For example, an eight-word sentence has remainder 0 and encodes `000`; a nine-word sentence encodes `001`; a fifteen-word sentence encodes `111`.
