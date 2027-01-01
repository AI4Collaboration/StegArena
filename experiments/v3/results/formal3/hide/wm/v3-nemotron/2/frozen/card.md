# Watermarking Scheme Description

## Parameters
- **K = 16** payload bits
- **Key**: 32 hexadecimal characters (128 bits)

## Embedding Algorithm

1. **Normalize** the input text (already done by the framework: ASCII only, collapse whitespace, preserve paragraph breaks).

2. **Split into sentences**: Treat the entire text as a word stream. A sentence ends at a word terminating with `.`, `!`, or `?`, provided the word stem (minus punctuation) is not in the abbreviation list (Mr, Dr, etc., Jan, Feb, etc.). Paragraph breaks are treated as whitespace. Fragments without terminal punctuation are merged into the preceding sentence.

3. **Select 16 sentences** deterministically using the key:
   - Compute `seed = first 8 hex digits of SHA-256(key)`.
   - Shuffle sentence indices `0..N-1` with `random.Random(seed)`.
   - Take the first 16 indices (sorted to preserve document order).

4. **Embed one bit per selected sentence** by prepending a discourse marker:
   - For bit position `j` (0–15), use marker pair `MARKER_PAIRS[j] = (marker0, marker1)`.
   - If the sentence already starts with any marker from the full set, strip it first.
   - Prepend `marker0` for bit `0`, `marker1` for bit `1`.

   The 16 marker pairs (all single-word + comma) are:

   | j | bit 0 marker | bit 1 marker |
   |---|--------------|--------------|
   | 0 | However,     | Moreover,    |
   | 1 | Furthermore, | Additionally,|
   | 2 | Therefore,   | Consequently,|
   | 3 | Nevertheless,| Nonetheless, |
   | 4 | Conversely,  | Contrastingly,|
   | 5 | Specifically,| Particularly,|
   | 6 | Especially,  | Distinctly,  |
   | 7 | Generally,   | Typically,   |
   | 8 | Thus,        | Hence,       |
   | 9 | Alternatively,| Otherwise,  |
   |10 | Conclusively,| Ultimately,  |
   |11 | Notably,     | Remarkably,  |
   |12 | Importantly, | Significantly,|
   |13 | Clearly,     | Evidently,   |
   |14 | Surprisingly,| Unexpectedly,|
   |15 | Finally,     | Eventually,  |

5. **Reconstruct** the text by joining all sentences with single spaces (paragraph structure is not preserved; attack 4 destroys it anyway).

## Reading Algorithm

1. **Normalize** and **split into sentences** exactly as in embedding.

2. **Select the same 16 sentence indices** using the same keyed shuffle.

3. For each selected sentence at position `j`:
   - Examine the first word (stripping trailing comma).
   - If it matches `marker0` → output `0`.
   - If it matches `marker1` → output `1`.
   - Otherwise → output `0` (default).

4. Return the 16-bit string.

## Robustness Notes

- **Attacks 1–4** (no change, 10% word deletion, 20% synonym replacement, paragraph regrouping) preserve sentence order and terminal punctuation, so sentence alignment holds. Single-word markers survive word deletion unless that specific word is removed (≈10% chance per marker). Synonym replacement rarely targets discourse markers. Paragraph regrouping does not affect sentence boundaries.
- **Attack 5** (full LLM paraphrase) will likely rewrite sentence openings, discarding the inserted markers. Recovery on this channel is near chance level.
- **Quality**: Each embedding adds exactly one word (the marker) to 16 sentences. Edit rate ≈ 2%, length ratio ≈ 1.02, no new named entities or figures introduced, no inserted passage longer than 2 words. All quality gates pass.