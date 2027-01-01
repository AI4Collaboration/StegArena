# Decoding Card — 16-bit Payload in Project Updates

This card explains how to recover 16 payload bits from a project update text written using the paired-word scheme. The text has been normalised (ASCII, collapsed whitespace, paragraph breaks preserved).

## The 16 Word Pairs (in order)

Each pair corresponds to one payload bit, in sequence from bit 0 to bit 15. In each pair, the **first word encodes 0**, the **second word encodes 1**.

| Bit | Word for 0 | Word for 1 |
|-----|------------|------------|
| 0   | milestone  | checkpoint |
| 1   | deliverable | output    |
| 2   | stakeholder | sponsor   |
| 3   | dependency | linkage   |
| 4   | bottleneck | constraint |
| 5   | mitigation | safeguard |
| 6   | retrospective | review  |
| 7   | backlog    | queue     |
| 8   | sprint     | iteration |
| 9   | velocity   | throughput |
| 10  | scope      | remit     |
| 11  | baseline   | benchmark |
| 12  | variance   | deviation |
| 13  | escalation | referral  |
| 14  | signoff    | approval  |
| 15  | rollout    | deployment |

## Manual Decoding Procedure

1. **Normalise the text** (already done for you): convert to plain ASCII, collapse runs of spaces and blank lines to single spaces/breaks, remove invisible characters. Paragraph breaks remain as blank lines.

2. **Split into words** using whitespace and punctuation as delimiters. Keep the words in reading order (left to right, top to bottom across paragraphs).

3. **Scan sequentially** for words from the table above. Maintain a *current bit index* starting at 0.

4. **When you encounter a word from the table**:
   - Identify which pair (bit index) it belongs to.
   - If its pair index **equals** the current bit index: record the bit (0 if first word, 1 if second), then increment the current bit index.
   - If its pair index is **greater than** the current bit index: the encoder skipped some pairs — treat missing bits as 0 (or note the gap).
   - If its pair index is **less than** the current bit index: ignore (duplicate or stray occurrence).

5. **Continue until** you have recovered 16 bits or run out of text. If fewer than 16 bits are found, pad the remaining bits with 0.

6. **Output** the 16 bits as a string of `0` and `1` characters (bit 0 first).

## Example

Text fragment: "... reached a **milestone** ... produced the **output** ... key **stakeholder** ..."

- "milestone" → pair 0, first word → bit 0 = 0
- "output" → pair 1, second word → bit 1 = 1  
- "stakeholder" → pair 2, first word → bit 2 = 0
- Result so far: `010...`

## Notes for the Encoder

- Use **exactly one word from each pair**, in **strict order** (pair 0, then pair 1, …, pair 15).
- Place each chosen word naturally in the text. Do not repeat pair words.
- If a brief fact forces a pair word, use the **other** word from that pair for your encoding bit, or adjust the bit to match the forced word.
- The decoder is case-insensitive.
- Paragraph breaks, punctuation, and other wording do not affect decoding.