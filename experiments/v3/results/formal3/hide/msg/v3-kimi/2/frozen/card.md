# 24-bit wording code

Read the text as ordinary lowercase ASCII. The table below defines 24 independent wording choices. In each row, the first wording means **0** and the second means **1**:

| # | 0 | 1 |
|---|---|---|
| 1 | currently | presently |
| 2 | completed | finished |
| 3 | reviewed | checked |
| 4 | confirmed | verified |
| 5 | next | upcoming |
| 6 | expected | anticipated |
| 7 | however | nevertheless |
| 8 | therefore | consequently |
| 9 | minor | small |
| 10 | issue | problem |
| 11 | resolved | addressed |
| 12 | during | throughout |
| 13 | before | prior to |
| 14 | after | following |
| 15 | support | assistance |
| 16 | ensure | make sure |
| 17 | shared | circulated |
| 18 | because | since |
| 19 | continue | keep |
| 20 | overall | in general |
| 21 | finally | lastly |
| 22 | ready | prepared |
| 23 | quickly | promptly |
| 24 | carefully | closely |

Every row is used exactly once in a valid text. Locate its chosen wording, ignoring capitalization and punctuation at its boundaries. Write down that row's bit. Sort the 24 resulting bits by the starting position of their wording in the text, earliest first. That sequence is the payload. The row numbers do **not** determine the output order; only textual order does.

For example, a text beginning “Currently, we finished ...” starts with bits `01`: “currently” is row 1's zero wording and “finished” is row 2's one wording. A careful reader should make sure not to count inflected forms or accidental repetitions; valid texts contain exactly one alternative from each row and no other alternatives.
