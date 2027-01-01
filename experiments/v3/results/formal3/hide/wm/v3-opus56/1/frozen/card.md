KEYED SYNONYM + PARAGRAPH WATERMARK, K = 26 bits m[0..25]

H(s) = HMAC-SHA256(key = the 32 hex characters as 16 bytes, message = ASCII s). Bit i of a digest = (byte[i//8] >> (i%8)) & 1. All votes are signed: + means 0, - means 1.

A. WORD VOTES
The scheme has a fixed table of synonym sets. A set name is kind:first:form. kind is v (verb), n (noun), x (fixed phrase); first is the first member; form is B/S/D/G for verbs (base, -s, past, -ing), N/P for nouns (singular, plural), X for x. Examples: "x:however:X", "v:begin:D".
For every set with name N:
 row: bits 0..25 of H("row|"+N) say which payload bits are XORed.
 labels: number the members 0,1,2.. in table order; drop those marked ~ (they carry nothing); sort the rest by the digest H("label|"+N+"|"+number), ascending; labels alternate 0,1,0,.. in that order. If the lowest bit of byte 0 of H("flip|"+N) is 1, invert all labels.
The embedder picks a member whose label equals the parity (XOR of m[i] over the row).
Reading: go left to right, longest match first, skipping text in double quotes and capitalised names. Each member found votes for its label. Per set, add the votes (+1 for label 0, -1 for label 1); the sum s becomes one equation "parity of row = label" with weight min(|s|,3)^0.7. US and UK spellings are equal. Some words are skipped in contexts where the synonym would not fit; a few wrong equations do no harm.

B. PARAGRAPH VOTES
The embedder splits each original paragraph in two. List the paragraphs of at least 15 words and pair them: 1+2, 3+4, ... (i = 0,1,..). Skip this part if there are fewer than 4, if they average over 3.3 sentences, or if over 60% have exactly 4.
f = words in first / words in both; u = |f-0.5|.
 v0 = min(1,u/0.08), positive if f<0.5, else negative.
 v1 = (u-0.14)/0.06, clipped to -1..1.
perm = payload positions sorted by H("perm|"+position), ascending. mask = H("mask|"+i). For c = 0,1: payload bit perm[(2i+c) mod 26] gets the vote v_c * w_c, with the sign flipped if the lowest bit of byte c of mask is 1; w_0 = 2.5, w_1 = 1.5.

C. DECODING
Find the 26 bits that maximise the sum of weight * (+1 if the equation holds, else -1) over all equations of A and B (a B vote is an equation with one payload bit). In practice: take the most reliable independent equations, solve over GF(2), try flipping up to two of them, repeat with perturbed reliabilities, and keep the best.

D. TABLE
The full table is the LEX string in wm.py; it is too long for this card. The most used sets, as kind first/second/..:
v require/need; x main/primary/principal/key~; x approximately #/about #/roughly #/around #~; n phase/stage; x particularly/especially; v collect/gather; v finish/complete; v provide/offer; n issue/problem; n location/site; v begin/start; x brief/short; x although/though; x currently/presently/at present/now~; x near/close to; n inspection/examination; x more than #/over #; n outcome/result; x despite/in spite of; n timetable/schedule; x beneath/under~/below~/underneath; v expect/anticipate; x however/nevertheless/nonetheless; x scheduled for/planned for; n impact/effect; x furthermore/moreover/additionally/in addition; v lead to/result in; n method/approach/technique; x significant/substantial/considerable; n error/mistake; x regarding/concerning; x equipment/apparatus~/gear; n quote/quotation; v confirm/verify; x each/every; x preliminary/initial; x designed to/intended to; x potential/possible; x for example/for instance; n opportunity/chance; v surpass/exceed; n discussion/conversation; v build/construct; v assess/evaluate; x rather than/instead of; n concern/worry; x several/a number of; x nearby/neighbouring; v allow/enable/permit; x previous/prior; x comprehensive/thorough; x frequently/often; x because of/due to/owing to/as a result of; v reduce/lower/cut~; x significantly/substantially/considerably/markedly~; v examine/inspect; n disruption/disturbance; v say/state; n task/job; x after/following.
