# Recovery card: "Twenty Slots"

The text carries exactly **K = 20** payload bits. Each bit is encoded by a binary
word choice at one of twenty fixed slots. The slots appear in the text in the
same order as they are numbered below.

## Slot table

Each slot has two options. **Option A encodes bit 0, option B encodes bit 1.**

| # | Option A (bit 0) | Option B (bit 1) |
|---|------------------|------------------|
| 1 | recap            | rundown          |
| 2 | teammates        | colleagues       |
| 3 | began            | started          |
| 4 | finished         | completed        |
| 5 | on track         | on schedule      |
| 6 | now              | currently        |
| 7 | smooth           | steady           |
| 8 | goal             | aim              |
| 9 | plan             | approach         |
| 10 | issue            | snag             |
| 11 | fixed            | resolved         |
| 12 | review           | check            |
| 13 | next             | following        |
| 14 | final            | last             |
| 15 | strong           | good             |
| 16 | momentum         | pace             |
| 17 | share            | send             |
| 18 | remain           | stay             |
| 19 | confident        | sure             |
| 20 | happy            | glad             |

## How to recover the 20 bits

1. Work with a lowercase copy of the text. Spacing, line breaks and paragraph
   boundaries do not matter; only the sequence of words does.
2. Set a cursor at the very beginning of the text (before the first word).
3. For i = 1, 2, ..., 20, in order:
   - Scan forward from the cursor for the **earliest** position at which either
     option A or option B of slot i appears.
   - Matching is on **whole words only**, case-insensitive: "plan" matches the
     standalone word "plan", not the "plan" inside "planning". Two-word options
     such as "on track" must appear as two consecutive whole words.
   - If the match is option A, write down bit 0; if it is option B, write down
     bit 1.
   - Move the cursor to just past that matched word and continue with slot i+1.
4. The 20 bits written down, in order, are the payload.

In a well-formed text every option word occurs exactly once, at its own slot,
so the earliest-match rule is unambiguous. If neither option of a slot can be
found at or after the cursor, write down bit 0 for that slot and leave the
cursor where it is (this fallback only triggers on texts that were not
written under the scheme).

Automated version: `python decode.py FILE` prints the 20 bits as characters
`0` and `1` (slot 1 first).
