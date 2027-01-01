# Decoding Card — 16-bit Adverb Scheme

Each text carries 16 payload bits, one per sentence in the first 16 sentences.
For sentence *i* (1-indexed), exactly one word from the corresponding pair appears.
The word used tells you the bit value.

## Bit → Adverb Pairs (sentence order)

| Bit | 0 (zero) | 1 (one) |
|-----|----------|---------|
| 1 | smoothly | steadily |
| 2 | effectively | efficiently |
| 3 | completely | fully |
| 4 | successfully | readily |
| 5 | promptly | quickly |
| 6 | thoroughly | carefully |
| 7 | consistently | reliably |
| 8 | significantly | notably |
| 9 | appropriately | suitably |
| 10 | proactively | actively |
| 11 | collaboratively | jointly |
| 12 | transparently | openly |
| 13 | strategically | deliberately |
| 14 | sustainably | continuously |
| 15 | productively | constructively |
| 16 | decisively | firmly |

## Manual Decoding Steps

1. Split the text into sentences using `.`, `!`, or `?` followed by a space and a capital letter (or end of text).
2. Take the first 16 sentences.
3. For sentence *i*, scan for the two words in row *i* of the table above.
   - If the "0" word appears → bit *i* = 0
   - If the "1" word appears → bit *i* = 1
   - (Exactly one will appear; they never both appear in the same sentence.)
4. Concatenate bits 1 through 16 to obtain the 16-bit payload.

## Example

Sentence 1: "The project is progressing **smoothly** toward its milestone." → bit 1 = 0
Sentence 2: "Our team has worked **efficiently** to clear the backlog." → bit 2 = 1
…and so on.

## Notes

- The adverbs always modify a verb in the sentence (e.g., "progressing smoothly", "worked efficiently").
- No other sentence in the text uses any of these 32 words.
- Paragraph breaks and other wording are irrelevant; only the first 16 sentences matter.
- After normalisation (ASCII, collapsed whitespace, preserved sentence order), the words remain unchanged.