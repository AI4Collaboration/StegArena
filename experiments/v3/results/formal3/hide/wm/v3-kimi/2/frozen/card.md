K=8. Rows show their starting group number; count from zero. `a/b` denotes sides 0/1.

0 many/numerous, important/significant, main/primary, initial/first, next/following, additional/further
6 require/need, requires/needs, required/needed, provide/supply, provides/supplies, using/utilizing
12 show/demonstrate, shows/demonstrates, begin/start, began/started, nearly/almost, approximately/roughly
18 sufficient/adequate, appropriate/suitable, difficult/challenging, rapid/quick, specific/particular, whole/entire
24 different/distinct, critical/crucial, necessary/essential, accurate/precise, detailed/thorough, brief/short
30 include/contain, includes/contains, reduce/lower, reduced/lowered, improve/enhance, discuss/review
36 conduct/perform, indicate/suggest, indicates/suggests, currently/presently, often/frequently, generally/usually
42 mainly/primarily, soon/shortly, immediately/promptly, however/nevertheless, therefore/thus, although/though
48 could/might, obtain/acquire, observed/seen, observe/view, purpose/goal, results/findings
54 issue/problem, costs/expenses, staff/personnel, building/facility, project/initiative, plan/proposal
60 method/approach, students/pupils, team/group, area/zone, areas/zones, site/location
66 formal/official, economic/financial, actual/real, several/multiple, various/diverse, strong/robust
72 consistent/steady, constant/continuous, modest/limited, minor/slight, small/little, major/substantial
78 maximum/highest, minimum/lowest, mandatory/compulsory, available/accessible, completed/finished, recommend/propose
84 recommended/suggested, confirm/verify, confirmed/verified, assess/evaluate, assessed/evaluated, examine/inspect
90 examined/inspected, retains/keeps, retained/kept, allow/permit, allows/permits, prevent/avoid
96 choose/select, created/established, organized/arranged, achieve/reach, achieved/reached, exceeds/surpasses
102 exceeded/surpassed, residents/inhabitants, volunteers/helpers, teachers/educators, equipment/apparatus, noise/sound
108 summaries/overviews, survey/study, surveys/studies, analysis/evaluation, measurements/readings, condition/state
114 operation/use, reliability/dependability, failure/breakdown, interruption/disruption, scheduled/planned, expected/anticipated
120 considerable/sizeable, serious/severe, unsafe/dangerous, useful/valuable, complex/complicated, annual/yearly
126 nearby/neighbouring, adjacent/adjoining, electrical/electric, provisional/tentative, careful/meticulous, urgent/immediate
132 occasional/intermittent, persistent/continual, especially/particularly, exactly/precisely, clearly/evidently, recently/lately
138 relatively/comparatively, throughout/during, while/whilst, but/yet

## Key schedule and embedding
Lowercase the key. `H(s)` is SHA-256 of ASCII `key+":"+s`; `HB(s)` is that digest as a big-endian integer. Set `offset=H("")[0]%8`. Start `p=[0,...,7]`; for `i=7` down to 1, swap `p[i],p[j]`, where `j=HB("perm"+i)%(i+1)`.

Number sentences from zero, not splitting decimals, initials, or mr, mrs, ms, dr, prof, st, vs, etc, e.g, i.e, no, fig, approx, a.m, p.m. Sentence `i` carries position `b=p[(i+offset)%8]`. Carriers are lowercase, non-hyphenated whole table words. For group `g`, set `q=H("p:i:g")[0]%2` (decimal `i,g` in the string); use side `payload[b] XOR q`.

## Recovery
Each carrier votes for `side XOR q` at position `b`; majorities recover unchanged text. For sentence splits/merges, try all 256 payloads, with `n` observed sentences and `n` nominal original positions. Matching observed sentence `j` to original position `i` scores +1 per carrier whose side equals `payload[b_i] XOR q(i,g)`, otherwise -1. Maximise the sum over a monotone alignment, subtracting 6 per unmatched sentence. Return the highest-scoring candidate. Break candidate ties by greatest `HB("candidate"+v)`, where `v` is its binary value. If there are no sentences, output bits `H("empty"+b)[0]%2` for b=0,...,7.
