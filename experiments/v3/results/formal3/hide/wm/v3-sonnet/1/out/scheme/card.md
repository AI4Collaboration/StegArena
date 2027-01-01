Each carrier: parity(mask AND payload) = form_bit XOR off. Payload b0..b23.
H(s)=HMAC-SHA256(bytes.fromhex(key),s). x=big-endian int of H("carrier|NAME"); mask bit t = bit t of x; off = bit 200.

A) SYNONYMS. Token: [A-Za-z0-9]+, joined across inner . , : ' - p/n = token before/after the phrase, lowercase, empty unless one space lies between. Scan left to right; skip if touching a hyphen, or capitalised with p nonempty. NAME="FIRST S": FIRST = group's first form, S = floor(4*token_index/token_count). Sort the group's forms by H("class|form"); form_bit = rank mod 2. Weight 1 for the first listed form of each form_bit, else 0.4.
Table "condition:group,group":
X:nearly/almost,currently/at present,for example/for instance,particularly/especially,largely/mainly,often/frequently,fully/completely,simply/merely,assessed/evaluated,examined/inspected,found/discovered,required/needed,began/started,conducted/carried out,established/set up,expected/anticipated,collected/gathered,organized/arranged,located/situated,concluded/ended,significantly/substantially,previously/formerly,generally/broadly,complex/complicated,costs/expenses,led to/resulted in,lead to/result in,focus on/concentrate on,associated with/linked to,rather than/instead of
N:approximately/roughly/about/around,over/more than
S:however/nevertheless,therefore/consequently/thus,additionally/in addition,to date/so far
B:furthermore/moreover,although/though
A:due to/because of/owing to,as well as/along with,before/prior to,despite/in spite of,regarding/concerning,near/close to,beside/next to,reduce/lower,completed/finished,maintained/kept,identified/pinpointed,highlight/underline,highlighted/underlined,affect/influence,produced/generated,received/obtained,exceeds/surpasses,limit/restrict,causing/triggering,transferred/moved,supports/backs,protect/safeguard,provides/offers,provided/offered
V:show/demonstrate,showed/demonstrated,indicate/suggest
T:noted/observed,believe/think
M:begin/start,assess/evaluate,examine/inspect,address/tackle,provide/supply
J:main/primary/principal,crucial/vital,additional/extra,annual/yearly,small/modest,potential/possible,necessary/essential,immediate/urgent,sufficient/adequate,limited/restricted,funding/financing,positive/encouraging,specific/particular,remain/stay,remains/stays,allow/enable,allowing/enabling,each/every
D:first/initial,complete/full,recent/latest
O:issue/problem,methods/approaches,impact/effect,challenge/difficulty,concern/worry,meeting/session,opportunity/chance,process/procedure,trip/excursion
R:require/need,requires/needs
Y:but/yet
Conditions. D0= the a an this that these those its their our his her my your each all any. X always. N n is a number (digits/word); p not how bring brought set take took. S p,n empty. B p empty. A n in D0. V n in D0 or that why how. T n=that. M p in to will would can could may might must should we they i you not and. J n nonempty, not of with to than from and or in that for other school street road a an the, not -ly. D J and p in D0. O p in D0 or main primary key one another no some further. R n in a an the our your careful further additional. Y p empty, n nonempty, not also rather; no earlier "not" in sentence.

B) OTHERS (weight 1; S=floor(4*char_pos/length))
"clause WORD S": "[,] WORD", WORD = but/while/although, or "and" before it/we/they/there/this; 1=comma.
"intro PHRASE": sentence-opening In/On/At/After/Before/During/Over/For/Since/Under/Within/Throughout phrase (2-5 words, PHRASE lowercased) before we/they/it/there/the/our/this/each; 1=comma after it.
"that VERB S": reporting verb (noted, found, showed, ensure, said...) before a clause; 1="that" present.
"relative NOUN VERB": "NOUN that/which VERB" (VERB = is are was were can will has have would could may might); NOUN lowercased; 1=which.

DECODE: per NAME sum weight*(1-2*(form_bit XOR off)). Find the 24 bits agreeing best, weight min(|sum|,3)^0.6: solve over GF(2) on the most reliable independent equations, try flipping up to 4, keep the best.
