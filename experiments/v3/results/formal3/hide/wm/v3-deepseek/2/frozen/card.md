# Keyed synonym watermark (K=48)

Key: 32 hex chars. H(...) = first 8 bytes of SHA-256 of the arguments joined by NUL, as a big integer. Normalise the text first: ASCII, collapse whitespace, one blank line between paragraphs.

## Carrier lexicon
Each line is "group-id variant/variant/...". The module has more groups; these frequent ones carry most sites.

0 provide/supply/offer/deliver
2 get/obtain/receive/acquire
3 create/produce/generate
4 use/employ/apply
5 need/require/demand
6 help/assist/support/aid
7 start/begin/commence/initiate
11 find/discover/identify
12 keep/maintain/retain/preserve
16 fix/repair/resolve
22 include/contain/cover/comprise
25 suggest/propose/recommend/advise
29 remain/stay
34 affect/influence/impact
39 measure/assess/evaluate/gauge
40 record/document/log
41 observe/notice/witness
45 discuss/debate/review
50 install/fit/place
54 handle/manage/tackle
56 lead/guide/direct
59 live/reside/dwell
68 monitor/watch
69 collect/gather/assemble
75 request/ask for/seek
124 meet/fulfil
132 problem/issue/difficulty/challenge
137 plan/strategy/proposal
139 member/participant/representative
140 work/activity
141 project/initiative/undertaking
142 system/framework/structure/arrangement
143 level/degree/extent
146 way/method/approach/means
148 area/region/zone
149 location/site/spot
150 time/period/interval/span
152 cost/expense/price/charge
159 risk/danger/hazard/threat
172 service/amenity
173 community/neighbourhood/locality
174 resident/occupant/inhabitant
175 council/authority/administration
178 school/academy/institute
179 student/pupil/learner
181 event/occasion/incident
183 budget/allocation
194 noise/sound
195 air/atmosphere
209 important/significant/key/crucial
211 small/little/minor/modest
216 main/primary/principal/chief
217 new/novel/fresh/recent
218 old/former/previous/earlier
263 modern/contemporary/current
265 local/regional/nearby
268 public/civic/communal
272 total/overall
278 brief/short/concise
279 long/lengthy
294 early/initial/first
295 final/last
296 next/subsequent
297 future/forthcoming/upcoming
300 regular/routine/consistent
303 constant/continuous/steady
369 about/approximately/around/roughly
371 also/additionally/furthermore/moreover
374 currently/now/presently
381 especially/particularly/notably
## Sites
Tokenise into words [A-Za-z]+ (apostrophes allowed). Scan left to right; at each word try the longest lexicon phrase (up to 3 words) whose words are separated by whitespace only. Skip a match if it is capitalised mid-sentence, if it belongs to a fixed phrase (in fact, in place, at present, rather than, instead of, due to, per cent, ...), or if a simple part-of-speech test disagrees with the group type (verb/noun/adjective/adverb). For each accepted site record group id g, variant index v, and sentence index s = number of . ! ? before the match.

## Classes
For group g with variants V, sort V by H("c",g,variant). The first floor(|V|/2) in that order are class 0, the rest class 1. Every group therefore has both classes.

## Bit index
j = H("i",g,s) mod 48. The site must carry payload bit j.

## Embedding
If the current variant already has class equal to bit j, leave it. Otherwise replace it with the variant of the wanted class whose spelling is closest (Levenshtein) to the current variant, keeping inflection and capitalisation. Roughly half the sites change.

## Reading
For each site in the marked text compute j and the class c of the observed variant. Add +1 if c=1, -1 if c=0, to score[j]. Bit j is 1 iff score[j]>0, otherwise 0. A bit with no sites reads 0. A wrong key randomises classes and indices, so the result is noise.
