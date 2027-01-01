# Watermark recovery (key = 32 hex chars, K = 24 bits)
Normalise: ASCII only, curly quotes/dashes -> ASCII, "..." for ellipses,
single spaces, blank-line paragraphs.
H(s) = integer from the first 8 bytes (big-endian) of SHA-256(s).
Sentences end at . ! ? unless inside a number (4.86) or after an
abbreviation (Mr, Dr, St, vs, e.g, i.e, etc, a.m). Carriers:

**syn** — pairs below (V verb, N noun, A adjective, D adverb; DS = D but
not sentence-final). Pair a/b: state 0 = a, 1 = b. Count occurrences of
either word in that grammatical role (judge by context). State = majority
variant, ties 0. id = "syn|a".
V use/utilize show/demonstrate help/assist get/obtain allow/permit begin/commence finish/conclude provide/deliver ensure/guarantee need/require reduce/decrease raise/boost conduct/perform happen/occur affect/influence ask/request recommend/advise want/wish N cost/expense issue/problem target/objective method/approach plan/proposal result/outcome area/region place/location task/assignment job/position manager/supervisor student/pupil teacher/instructor number/figure amount/quantity type/kind process/procedure policy/guideline source/origin effect/impact fall/drop failure/setback support/backing risk/hazard damage/harm material/substance background/history occasion/opportunity conclusion/summary concern/worry pattern/trend rate/ratio boundary/border A small/modest important/significant main/principal early/initial current/existing necessary/essential final/last clear/obvious visible/apparent safe/secure direct/straightforward complex/complicated detailed/thorough D several/various often/frequently nearly/almost roughly/approximately also/additionally however/nevertheless moreover/furthermore therefore/consequently but/yet significantly/substantially DS although/though
**cap** — nouns: mid-sentence occurrences not sentence-initial, not beside
a capitalised word, not beside a digit. State 1 = majority capitalised.
id = "cap|word". approval archive association audit budget campus collection community council county crabs crop dashboard data depot district equipment event facility funding generator grain grains group initiative inspection installation inventory laboratory level maintenance members meter meters motor network noise observation office oyster partnership phase pilot presentation project residents restoration safety schedule school seed seeds service silt site staff storage system team temperature total training trip unit vendor volunteers wing workshop yard
**ox** — each and/or continuing a list of >=3 items (earlier comma in the
same list within ~45 chars): state 1 = comma right before it.
id = "ox|and|word-before|word-after".
**intro** — sentence opens with a P word (preposition; 2nd word not a
determiner; a determiner within the next two words) or an L word (loose
adverb). P: state 1 = comma on the 2nd or 3rd word. L: state 1 = comma
right after word 1. id = "intro|word1|word2".
P about above across after against among before behind below beside between down for from into near off onto out over since than through under until via with within without
L also currently eventually finally first generally indeed instead meanwhile next notably now often originally otherwise overall perhaps previously recently second sometimes specifically still then third today typically yet
**Selection.** (type,id) used iff H(key#S#type|id) mod 10000 < rate
(syn 8500 cap 7500 ox 5500 intro 5500); bit = H(key#B#type|id) mod 24.
**Drafting.** Bits with no carrier (in order) take the unused syn/cap
carrier with largest H(key#D#bit|type|id); bits with <3 carriers draft more
such carriers likewise while >=4 remain unused.
**Reading.** Add weight 3 (syn), 3 (cap), 2 (ox), 2 (intro) to votes[state]
of each used carrier's bit. Bit = 1 iff votes[1] > votes[0]; empty bit
reads 0. Another key selects other carriers, so it cannot give the payload.