# Decoder card — sentence-initial letters

The text carries **20 payload bits**, one per sentence, encoded in the first
letter of each sentence. A vowel (a, e, i, o, u) stands for bit **1**; any
other letter stands for bit **0**. Sentence-initial words are a free choice
for any writer, so the carrier blends into normal prose.

## Recovery steps

1. The text you hold should already be in plain ASCII form. If not, first
   replace curly quotes/dashes with plain ones, drop any invisible or
   look-alike characters, collapse runs of spaces, and treat a blank line as
   a paragraph separator. None of this changes the letters.

2. Split the text into sentences in reading order. A sentence ends at a
   period (`.`), question mark (`?`) or exclamation mark (`!`) that is
   followed by whitespace or the end of the text. A dot with no space after
   it (as in `3.5` or `v2.1`) does not end a sentence. Paragraph breaks
   count as whitespace.

3. For each sentence, take its **first letter** (skip any leading digits,
   quotes or symbols; if a sentence has no letter at all, skip it).
   Lowercase it.

4. Map that letter to a bit: `a e i o u` -> `1`; every other letter -> `0`.

5. Collect the bits in sentence order and stop after 20. Written as a plain
   string of 20 characters `0`/`1`, this is the payload.

## Worked example

Take the opening sentences: "The pilot group expanded again this week." and
"Overall adoption held steady." — `T` -> 0, `O` -> 1, so the payload begins
`01...`.

Notes: the sender writes every sentence to start with a letter (never a
digit), so step 3's skip rule is only a safeguard. `python decode.py FILE`
performs the same steps and prints the 20-bit string.
