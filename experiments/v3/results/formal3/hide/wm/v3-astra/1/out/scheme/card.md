# Four-bit keyed word-choice watermark

`K` is 4.  The marked copy uses only ordinary, interchangeable vocabulary: every occurrence of a listed word is changed to the other word in its pair, or left as that member, according to the payload.  The list below is numbered from 0, and is also the complete list used by the scheme:

```
about/approximately, often/frequently, usually/generally,
especially/particularly, important/significant, primary/main,
specific/particular, brief/short, large/substantial, small/minor,
additional/further, potential/possible, provide/offer, show/demonstrate,
found/identified, allow/permit, use/employ, began/started,
begin/start, completed/finished, concluded/ended, located/situated,
include/contain, includes/contains, including/containing,
developed/created, developing/creating, maintain/keep, maintained/kept,
observed/noted, recorded/documented, reported/stated, requires/demands,
current/present, former/previous, separate/distinct, positive/favorable,
notable/remarkable, nearly/almost, help/assist, continue/proceed,
begins/starts, future/later, appropriate/suitable, accurate/correct,
sufficient/adequate, available/accessible, report/summary,
expected/anticipated, regular/routine, temporary/interim, issue/problem,
risk/concern, area/region, location/site, method/approach,
support/assistance, meeting/session, analysis/review, team/group,
staff/personnel, monitoring/observation.
```

To recover the bits, compare each occurrence with its pair: the first member is symbol 0 and the second is symbol 1 (ignore case).  For a pair numbered `n`, calculate `g = n mod 4`.  Sort the four numbers 0, 1, 2, 3 by the lexicographic 16-byte BLAKE2s digest of `key + 1F + "perm|" + str(number)`, where `1F` means the single hexadecimal byte `0x1f`; let `j` be the number at sorted position `g`.  Also calculate the first byte of BLAKE2s(`key + 1F + "mask|w|" + str(n)`) and take its low bit `m`.  Vote for `symbol XOR m` in payload position `j`.  The majority vote among all occurrences assigned to each position is the answer.  This redundancy is intentional: deleted words and a few synonym substitutions merely remove or corrupt votes.  Words not in the list are irrelevant, as are paragraph breaks and all formatting.
