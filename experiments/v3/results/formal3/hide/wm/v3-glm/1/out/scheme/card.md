# Watermark — keyed micro-edits over binary style sites (K = 6)

Texts are in canonical normal form. A *site* is a grammatically optional binary style choice:
state 1 = marked, 0 = plain. List all sites in document order (identical spans: keep the first).

1. Serial comma in a short lowercase list: "X, Y, and Z" = 1, "X, Y and Z" = 0. Items are 1-2
words, no verb/name/number word among them or the final item; final item <= 3 words. 2. Comma
before "but": "..., but ..." = 1, "... but ..." = 0. At most 14 words since the last sentence
end; the word before "but" is not a negative or universal pronoun (all, nothing, nobody, ...).
3. Comma after a sentence-initial date phrase: "In June," / "On 14 May 2024," = 1; without the
comma = 0. Phrase = 1-3 tokens from month/weekday names, 4-digit years, day numbers (st/nd/rd/th
optional). 4. Comma after a sentence-initial connective (Thus, Hence, Then, Also, Now, First,
Second, Third, Finally, Overall, Instead, Similarly, Next, Still, Meanwhile, ...): "Thus,"
= 1, "Thus the" = 0. 5. Hyphen in compound modifiers: "re-open" = 1,
"re open" = 0. The pair is (a) a prefix from {re, co, non, pre, post, sub, semi, anti, counter,
super, multi, ultra, extra, inter, intra, trans, micro, macro, pseudo, quasi, self, cross} + a
lowercase word of 3+ letters (not a function word), or (b) a measure/number word (long,
short, low, high, north..west, mid, night, day, week, month, year, term, cost, time, city,
two..ninety, hundred) + a time/unit word (week, month, year, day, hour,
minute, term, cost, saving, light, frequency, pitched, member, block, lift, clean, being, known,
sized, old, new, end, run, span, level, number words; plurals ok), followed by a lowercase noun. 6. "78%" = 1, "78 percent" = 0. 7. Dotted time: "9:30
p.m." = 1, "9:30 pm" = 0 (a.m./am, p.m./pm); only when not immediately followed by . , ; : ! ?
8. Sentence-final "as well": ", as well." = 1, "as well." = 0. 9. towards/amongst/amidst/whilst = 1; toward/among/amid/while
= 0. 10. British spelling = 1, American = 0 (lowercase) for standard UK/US pairs: -our/-or (colour, neighbour), -re/-er (centre,
metre, theatre, litre, fibre), -ise/-ize verbs (organise, recognised, specialised, summarise,
utilise, prioritise), doubled consonants (travelled, cancelled, modelled, fuelled, traveller,
counsellor), and programme/program, catalogue/catalog,
judgement/judgment, defence/defense, offence/offense, licence/license, enrolment/enrollment,
instalment/installment, fulfil/fulfill, skilful/skillful, jewellery/jewelry, grey/gray. 11.
Ordinal day after a month name: "May 15th" = 1, "May 15" = 0. 12. Thousands separator for values
>= 10000: "74,000" = 1, "74000" = 0.

embed() rewrites every site into the state the payload requires (each edit touches 0-2
characters). read() recovers the 6 payload bits from the possibly damaged text.

## Key schedule

Let S be the 32-hex key string. H(x) = the 256-bit integer of SHA-256 over the bytes S then
b"|" plus each part's decimal string. rot = H("rot") mod 6; flip(g) = LSB of H("flip", g).

## Undamaged text

Number the sites 0, 1, 2, ... in document order (call it G). For site G the bit index is
b = (G + rot) mod 6 and the required state is payload[b] XOR flip(G), so payload[b(G)] = s(G)
XOR flip(G). Sites sharing b agree and give the bit.

## Damaged text

Deletion or synonyms can remove or add a site, shifting later numbering. Let observed sites be 0..m-1 with states s(i), and choose G(i) = i + d(i) with
d(i) nearly constant (it rises where sites were deleted, drops where one looks inserted). For a
candidate payload P the penalty is: 3 per site whose state differs from P[(G(i)+rot) mod 6] XOR
flip(G(i)); 1 per unit increase of d between neighbours (a deleted site); 4 per unit decrease
(an inserted site); 1 per unit of positive d(0), 2 per unit of negative d(0). Output the P
minimising total penalty over all 64 candidates and plausible shifts. A full paraphrase resets
most sites (payload then unrecoverable).


