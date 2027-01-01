# Sentence-length parity card

Read the message as ASCII after the stated normalisation. Split it at sentence-ending
periods, question marks, and exclamation marks followed by whitespace, or at the end
of the file. Number the resulting sentences from 1. (The messages made for this task
have no abbreviations ending in a period.) Only the first 16 sentences are used; if a
text has fewer than 16, treat each missing sentence as empty. Paragraph breaks do not
alter sentence counting.

For each of those 16 sentence slots, count the whitespace-separated tokens (a token is
any non-space run, so attached punctuation and a number each count as one token). Bit
i is 0 when slot i has an even token count and 1 when slot i has an odd token count.
Concatenate the 16 bits in sentence order, with no spaces or other characters.

The authored messages have exactly sixteen complete sentences and end with sentence
punctuation. Their paragraph breaks are only for readability and carry no information.
