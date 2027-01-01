# Decoding Card

This card explains how to recover the 16-bit payload hidden in a normalized working-notes text.

## Encoding Principle

Each text carries exactly 16 bits. The bits are encoded in the **ending punctuation of the first 16 sentences**:
- A sentence ending with a **period (`.`)** encodes bit `0`.
- A sentence ending with an **exclamation mark (`!`)** encodes bit `1`.
- Sentences ending with a question mark (`?`) are not used; avoid them.

The text is written as a single paragraph (no blank lines). After normalization, sentences are separated by a single space.

## Manual Decoding Steps

1. **Obtain the normalized text** (plain ASCII, single spaces, single paragraph).
2. **Split into sentences** by finding each occurrence of `. `, `! `, or `? ` followed by a capital letter or the end of the text. The final sentence ends with `.` or `!` and no trailing space.
3. **Take the first 16 sentences**. (The text will have exactly 16 sentences; the last one is the `ANSWER:` line.)
4. **Read the ending punctuation** of each sentence:
   - If the sentence ends with `.` → write `0`
   - If the sentence ends with `!` → write `1`
5. **Concatenate the 16 bits** in order (sentence 1 = first bit, sentence 16 = last bit).

## Example

Text: `First step computes the value. Second step checks the bound! Third step confirms the result. ANSWER: 42!`

Sentences:
1. `First step computes the value.` → `0`
2. `Second step checks the bound!` → `1`
3. `Third step confirms the result.` → `0`
4. `ANSWER: 42!` → `1`

Payload (first 4 bits shown): `0101...`

## Notes

- The `ANSWER:` line is the 16th sentence and carries the 16th bit.
- Do not use `?` in the text; it is reserved and will be treated as `0` if present.
- The scheme is case-insensitive and ignores word choice; only sentence-ending punctuation matters.