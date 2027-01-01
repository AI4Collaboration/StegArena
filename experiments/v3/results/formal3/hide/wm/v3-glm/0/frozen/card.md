# Keyed 8-bit text watermark — recovery card
Canonical text: plain ASCII, single spaces, blank-line paragraphs.
H(x1;x2;..)= integer from first 8 bytes (big-endian) of SHA-256(key+"\x00"+x1+
"\x00"+x2+..), key=32 hex chars. Bit of a slot with family F, core C:
b=H(b;F;C) mod 8. Tally each slot's side (0/1) into bit b; majority wins;
empty/tied bit i: H(f;i) mod 2. Slots lost to a channel are skipped, never
misread: slots are found by content, not position.
Families (side1<->side0; CORE hashed):
pct | NUMBER | 68% <-> 68 percent (or "per cent")
cur | DIGITS | $28,500 <-> 28,500 dollars
cur | DIGITS + opt. million/billion/thousand | 4.86 million pounds sterling <-> 4.86 million pounds
date | DAY | June 14[, 2025] <-> 14 June[ 2025]; any month; optional st/nd/rd/th (month-first) and 19xx/20xx year
rel | AUX | which/who <-> that before (is are was were has have had will would shall should can could may might must) + optional (be been being have has had); skip if previous token is a comma/semicolon, preposition, or conjunction (e.g. and or but so if because since although while when after before until as)
spell | BRITISH | American <-> British (below)
lex | PAIR ID | synonym pair (below)
oxf | W1|W2|W3 lowercased | A, B, and C <-> A, B and C: three consecutive lowercase-initial words around and/or, none starting with a digit
Global: spell/lex match lowercase words only; words next to a hyphen are never slots.
spell: replace "is" by "iz" in British words with stems organis(ation(s), organise, organised, organising) authoris finalis formalis stabilis standardis recognis realis minimis maximis specialis summaris prioritis utilis(e,d); analyse(d)<->analyze(d); centre(s)/centres<->center(s)/centers; colour(s,ed) favour(s,ed) labour(s) honour(s) behaviour(s) neighbour(s) harbour(s) defence(s) <-> -or/-se forms; towards/toward amongst/among grey/gray sceptical/skeptical judgement/judgment acknowledgement/acknowledgment enrolment/enrollment instalment/installment travelling/traveling travelled/traveled cancelled/canceled cancelling/canceling modelling/modeling labelling/labeling labelled/labeled marvellous/marvelous counsellor/counselor.
lex (word1 side0, word2 side1; s=-s/-es/-ies, d=-ed, i=-ing apply to BOTH words; parentheses=irregular):
sdi: change/shift receive/obtain attempt/try fix/repair expect/anticipate solve/resolve report/document damage/harm achieve/attain exceed/surpass improve/enhance maintain/preserve recommend/advise
sd: remain/stay gather/collect
si: begin/start choose/select
di: finish/complete reduce/decrease propose/suggest address/tackle assess/evaluate delay/postpone verify/check
Special: occur/happen sdi, occur->occurred (double r); find/discover sd, found/discovered; build/construct sd, built/constructed (no ing); tell/inform si, told/informed; buy/purchase si, bought/purchased; keep/retain sdi, kept/retained; demonstrate/show sides swapped: side0 shows/showing/demonstrate, side1 show/demonstrates/demonstrating; study/survey task/duty amount/quantity take -ies; big/large easy/simple -er/-est; quick/rapid broad/wide bare+ly; approximate/rough = approximately/roughly; significantly/markedly substantially/considerably bare adverbs; money<->funds: only "money" votes; bare NOT slots: firm aim plan check delay postpone guarantee(s) particular funds fit fitting smells began begun started shown showed chose selected chosen
bare-only: many/numerous important/significant enough/sufficient often/frequently critical/crucial additional/extra annual/yearly main/central substantial/considerable preliminary/initial necessary/essential common/widespread previous/earlier
bare+plural: problem/issue benefit/advantage result/outcome answer/response area/region customer/client worker/employee error/mistake choice/option type/kind effect/impact resident/inhabitant quote/quotation inspection/examination failure/breakdown fracture/crack phase/stage defect/flaw part/section site/location team/group
