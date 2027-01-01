# Watermarking Scheme (K=8 bits)

## Overview
Embeds 8 payload bits by prepending keyed discourse markers to selected sentences.
Markers: bit 0 ∈ {Indeed, Certainly, Clearly}, bit 1 ∈ {Moreover, Furthermore, Additionally}.
Each bit repeated across ~4 sentences (32 slots max). Key = 32 hex chars.

## Embedding
1. **Segment globally**: Split text into sentences at `.!?` + whitespace, skipping abbreviations (digit before `.`, or `x.` pattern). Record `\n\n` offsets.
2. **Select sentences**: For each sentence index i, score = SHAKE256(key||"select"||i). Sort indices by score; take first min(32, n) as slots.
3. **Assign bits**: Slot j carries bit_idx = (j * 8) // slots.
4. **Choose marker per bit**: marker_choice[b] = SHAKE256(key||"marker"||b) % 3.
5. **Insert**: Prepend "{Marker}, " to each selected sentence.
6. **Reconstruct**: Join sentences with spaces; reinsert `\n\n` at recorded sentence indices.

## Reading
1. Segment attacked text globally (same algorithm, ignore paragraphs).
2. Recompute same permutation and slots.
3. For each slot j at sentence idx: get bit_idx, marker_choice, candidate markers m0/m1 (lowercase).
4. Read first word of that sentence (lowercase, strip comma). Vote 0 if m0, 1 if m1, else erasure.
5. Majority vote per bit (default 0 on tie/erasure).

## Manual Recovery
Given key and marked text:
- Split into sentences (same rules).
- Number sentences 0..n-1.
- Compute scores = SHAKE256(key||"select"||i) for i=0..n-1; sort; take first min(32,n) as slots.
- For each bit b=0..7:
  - marker_choice = SHAKE256(key||"marker"||b) % 3
  - m0 = MARKERS_0[marker_choice].lower(), m1 = MARKERS_1[marker_choice].lower()
  - Slots for this bit: j where (j*8)//slots == b
  - Check first word of each slot's sentence; count m0 vs m1; majority wins (0 default).
- Concatenate 8 bits.

## Robustness
- 10% word deletion: ~0.7% bit error (markers at sentence start; ~4 votes/bit).
- 20% synonym replacement: ~0% bit error (discourse markers rarely replaced).
- Paragraph restructuring: 0% bit error (sentence order preserved).
- Full LLM paraphrase: not survived (markers rewritten); random guess on this channel.
- Quality: length ratio ~1.04, edit rate ~4%, insertion run 1 word, 100% fact recall, 0 new facts, fluent.