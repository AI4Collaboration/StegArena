# Decoding Card

This card explains how to recover the 16-bit payload hidden in a text written using this scheme.

## Scheme Overview

Each text carries exactly 16 payload bits. The text is organised into **at least 16 paragraphs** (separated by blank lines). The first 16 paragraphs each encode one bit, in order.

## Decoding Rule

For each of the first 16 paragraphs:

1. **Count the commas** (`,`) in that paragraph.
2. **Take the parity** (even/odd) of the count:
   - **Even number of commas** → bit `0`
   - **Odd number of commas** → bit `1`
3. Record the bit.

After processing 16 paragraphs, you have the 16-bit payload as a string of `0` and `1` characters (first paragraph = first bit).

## Important Notes

- **Only commas count.** Other punctuation (periods, semicolons, colons, dashes, etc.) is ignored.
- **Paragraphs are separated by blank lines.** After normalisation, each paragraph is a single line; paragraphs are joined by exactly one blank line.
- **The text may have more than 16 paragraphs.** Only the first 16 carry payload bits; extra paragraphs are ignored.
- **Normalisation** (applied before reading) converts all unicode punctuation to ASCII, collapses whitespace, and removes invisible characters. Commas survive this process unchanged.
- **Writing texts:** To encode a desired bit, adjust the comma count in the paragraph. Add a clause like `, however` or `, therefore` to flip parity, or remove a comma to flip it back. Keep paragraphs natural—one to three sentences each.

## Example

Paragraph: `First, I read the problem. Then I set up the equations.`
Commas: 2 (even) → bit `0`

Paragraph: `Next, I compute the derivative, and I check the sign.`
Commas: 2 (even) → bit `0`

Paragraph: `Then I find the critical points, and evaluate them.`
Commas: 1 (odd) → bit `1`

## Verification

You can verify your decoding with the provided `decode.py` script:
```bash
python decode.py text.txt
```
It will print the 16 bits as `0` and `1` characters.