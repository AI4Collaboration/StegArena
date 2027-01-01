"""Keyed lexical watermark: each synonym / "that" / comma choice carries one parity bit."""
import hashlib
import re

import numpy as np

K = 18
SPAN = 14          # code window: each carrier is a parity of SPAN consecutive payload bits

# Class line:  forms separated by "/" ; optional conditions after ";"
#   L= regex that must end the left context, R= regex that must start the right context,
#   XL= / XR= the same, forbidding. "*" before the forms: bit index also depends on the anchor word.
DET = r"(the|a|an|this|these|those|its|our|their|his|her|some|any|each|all)\b"
NUM = r"([0-9]|one\b|two\b|three\b|four\b|five\b|six\b|seven\b|eight\b|nine\b|ten\b|twelve\b|twenty|thirty|forty|fifty|sixty|seventy|half\b)"
MODAL = r"\b(to|will|would|can|could|may|might|should|must|we|they|not|also)"
BE = r"\b(is|are|was|were|be|been|being|remains|remain)"
CLASSES = r"""
*approximately/roughly/about ; R=NUM ; XL=\b(is|how|bring|brought|concerns?|talk|and)
*around/close to ; R=[0-9] ; XL=\b(turn|turned|wrap|wrapped|the|built|centred|centered)
nearly/almost
currently/presently ; XL=\b(than|the)
particularly/especially ; XL=\b(not|more|most) ; XR=(,|\.)
frequently/often ; XL=\b(more|most|less|how|as|very) ; XR=(used|enough)
additionally/in addition ; R=,
furthermore/moreover ; R=,
however/nevertheless ; R=, ; XL=\b(no|wh\w+)
therefore/consequently ; R=,
conversely/by contrast ; R=,
finally/lastly ; R=, we
significantly/considerably/substantially
approximate/rough ; R=(calculations?|estimates?|figures?|values?|cost)\b
additional/extra ; XL=\b(an) ; XR=(information is)
initially/at first ; XL=\b(than|the|not)
initial/early ; L=\b(the|our|an?) ; R=(findings|results|stages?|work|data|target|comparisons?|estimates?|feedback|observations?)\b ; XL=\ban
*purpose/aim ; L=\b(the|our|its) ; R=(was|is|of)\b ; XL=\bon
required/needed ; L=BE ; XR=(to by|of)
assist/help ; R=(DET|in\b)  ; XL=\b(an?)
assist with/help with
helped/assisted in ; R=\w+ing\b
help us/assist us in ; R=\w+ing\b
demonstrate/show/illustrate ; L=MODAL ; R=(how\b|that\b|DET)
demonstrates/shows/illustrates ; R=(how\b|why\b|that\b|DET)
demonstrated/showed ; L=\b(he|she|it|bell|\w+er) ; R=(a|an|how)\b ; XL=\b(has|have|had)
indicate/suggest ; R=(that|a|an)\b ; L=\b(results|findings|data|calculations|which|logs|figures)
identified/found ; L=\b(survey|review|team|we|has|have|had|was|were) ; R=(a|an|that|elevated|two|three|several)\b
observe/see ; L=MODAL ; R=(clear|an increase|a clear)
ensure/make sure ; R=(that\b|DET (\w+ ){0,2}(is|are|can|remains?|will)\b)
ensuring/making sure ; R=(that\b|DET (\w+ ){0,2}(is|are|can|remains?|will)\b)
obtain/get ; L=MODAL
remain/stay ; L=\b(will|would|to|should|can) ; R=(within|under|on|in|safe|open|dependent|at)\b
remains/stays ; R=(on track|within|under|dependent|open|safe)
remained/stayed ; R=(on track|within|under|dependent|open|safe)
maintain/keep ; R=(a|an|accurate|this) (\w+ )?(record|records|interest|log|momentum)\b
maintained/kept ; R=at\b
*begin/start ; L=(will|to|we|they|then) ; XR=(with a)
begins/starts ; XL=\b(that|the)
*began/started ; R=(on|in|at|to)\b
beginning/starting ; R=(in|on|at|to)\b ; XL=\b(the|a|is|are)
concluding/ending ; R=(on|at|in)\b
continue/carry on ; L=\bto ; R=(our|their|its)\b
intended/meant/designed ; L=BE ; R=to\b
allow/enable/permit ; R=(us|them|patrons|residents|staff|users|students)\b (\w+ )?to\b
allows/enables ; R=(us|them|patrons|residents|staff|users|students)\b (\w+ )?to\b
allowing/enabling ; R=(us|them|patrons|residents|staff|users|students)\b (\w+ )?to\b
utilize/use ; L=MODAL
purchase/buy ; L=MODAL
upcoming/forthcoming ; L=\b(the|our|an)
toward/towards
although/though ; XL=\b(even|as)
*rather than/instead of ; R=(DET|simply|\w+ing\b)
as well as/along with ; L=(,|\w) ; XL=\bjust ; R=(a|an|the)\b
such as/like ; L=, ; R=\w
including/among them ; L=, ; R=(the|a|an) (\w+ ){1,3}(,|and\b)
in order to/so as to
sufficient/adequate ; L=\b(a|the)
various/different ; L=\b(from|at|in|of|with|for|the) ; R=\w+s\b
numerous/many ; XL=\b(a|the|are|is|were|so|too|more)
several/a number of ; XL=\b(the|these|those|for|after|past|last|next|a) ; R=\w+s\b ; XR=(hundred|thousand|million)
crucial/essential/vital ; L=BE ; XR=(part|role)
necessary/needed ; L=BE ; XR=(to)\b
ongoing/continuing ; L=\b(the|our|an?) ; XL=\ban
encouraging/promising ; XR=(the|a|us)\b
located/situated ; R=(in|at|on|near|approximately|about|roughly)\b
entering/typing in ; R=(corrections)
*examined/inspected ; L=\b(we|then|were|was) ; R=(DET|[0-9]|by|for|,|\.)
verified/checked ; L=\b(we|had) ; R=(DET|[0-9])
recorded/logged ; L=\b(we) ; R=(DET|[0-9]|oyster)
*explained/described ; L=\b(he|she|who) ; R=(the|how)\b
emphasized/stressed ; R=(that|the)\b
emphasize/stress ; L=\b(to|i|we) ; R=(that)\b
highlights/underlines/underscores ; R=(the)\b
*highlighted/underlined ; R=(our|the)\b ; XL=\b(be|was|were)
anticipate/expect ; L=\b(we|i) ; R=(that)\b
believe/think ; L=\bwe ; R=(that)\b
request/ask ; L=\bwe ; R=that\b
seek/ask for ; L=\b(we|to) ; R=(DET|your)
recommend/advise ; L=\bwe ; R=(proceeding|that)\b
wish/want ; R=to\b ; L=\b(we|i)
discuss/talk about ; R=(DET)
examine/study ; L=\bto ; R=(DET)
determine/establish ; L=\bto ; R=(whether)
organize/arrange ; L=\b(will|to|also)
received/got ; L=\b(we|have|has) ; R=(DET|[0-9]|twelve)
attend/come to ; R=a meeting
amount would cover/sum would cover
conducted/carried out ; L=BE
collected/gathered ; L=BE
serves/supports ; R=(six|[0-9])
coincides/overlaps ; R=with\b
consists of/is made up of
consisted of/was made up of
opted/chose ; R=to\b
responsible/sensible ; R=decision
immediate/urgent ; R=(decision|action|attention)\b
modern/up-to-date ; L=\b(a|the)\b ; XL=\ban
increased/rose ; R=from\b
fell/dropped ; R=(by|from|to)\b
exceeded/surpassed ; R=(DET|[0-9]|that|our)
exceeds/surpasses
achieved/attained ; R=a\b
shows/displays ; L=\b(chart|table|map)
entirely/wholly
rapidly/quickly
brief/short ; L=\b(a|the)\b ; XL=\ban
akin/similar ; R=to\b
keen/eager ; R=to\b
pleased/glad ; R=to\b
restrictions on/limits on
limits/restricts ; R=(vehicle|access|movements|loading)
prohibits/bans ; R=\w+ing\b
mandatory/compulsory ; XL=\ban
forecast/expected ; L=\bnow ; R=for\b
scheduled/due ; L=\b(is|are) ; R=to (finish|begin|start|open)\b
scheduled/planned ; L=BE ; R=(for)\b
provisionally/tentatively
subject to/dependent on ; L=,
concentrate/focus ; R=on\b
regain/recover ; R=(three|two|[0-9])
generally/broadly ; L=BE
spoke to/spoke with
persisting/lasting ; R=until\b
pervasive/widespread ; XL=\ban
seamless/smooth ; L=\ba
resolved/fixed ; R=remotely
unexpected/unforeseen ; L=\b(the|an) ; XL=\ban
despite/in spite of
besides/apart from
despite this/even with this
for instance/for example
as a result/as a consequence
at present/at the moment
in the event of/in case of
with regard to/with respect to
at this stage/at this point
a variety of/a range of
in total/altogether ; R=(,|\.)
over the past/over the last
for the past/for the last
during the past/during the last
looking ahead/looking forward ; R=,
to conclude/in conclusion ; R=,
overall/on the whole ; R=,
*that/which ; L=\b(?!(said|says|so|such|is|are|was|were|means|ensure|ensuring|show|shows|showed|shown|suggest|suggests|indicate|indicates|found|confirmed|believe|think|note|noted|reports|explained|emphasized|recognise|recognize|understand|hope|confident|clear|now|given|provided|fact|evidence|likely|expected|estimate|revealed|mean|agreed|stated|than|and|but|or|this|out|recommend|request|anticipate|told|us|aware|sure))[a-z]{4,} ; R=(is|are|was|were|has|have|had|will|would|can|could|may|might|should|must|do|does|did|not|cannot|now|also|often|currently)\b
*may/might ; R=(be|need|have|also|require|feel|not be)\b
could be/might be
*over/more than ; R=(about )?[0-9][0-9,]*[0-9] (?!(to|and)\b) ; XL=\b(is|are|turn\w*|hand\w*|take\w*|took|was|were|and|all|starting|k?m)
*need to/have to ; L=\b(will|would|we|they|i|you|may|might)
*needs to/has to
*needed to/had to ; L=\b(we|they|i|he|she)
*plan to/intend to ; L=\b(we|they|i|also)
plans to/intends to
planning to/intending to
aims to/seeks to
aim to/seek to ; L=\b(we|they)
*all the/all of the ; R=\w ; XL=\b(at|after)
*after/following ; L=(,|\.|^|\bshortly|\bimmediately) ; R=(the|a|an|this|our|his|her|their)\b
not just/not merely
*simply/merely ; L=\b(not|than)
*previously/formerly ; R=(unavailable|invisible|known|used|a )
*sometimes/at times
*usually/typically ; XL=\b(than|as|not)
normally/ordinarily
*clearly/plainly ; R=(state|show|label)
*subsequently/later ; L=\b(was|were|and)
*together/jointly ; L=\b(work|working|worked)
*specifically/in particular ; R=, ; XL=\b(more)
*thus/hence ; L=, ; R=,
*directly/straight ; R=(to|into|from)\b
*fully/completely ; L=\b(is|are|was|were|be|been|not)
*issue/problem ; L=\b(this|the|a|that|one|main|primary|key|serious) ; R=(,|\.|;|of\b(?! the (magazine|journal))|is\b|was\b|with\b|and\b|before\b|will\b)
*issues/problems ; R=(,|\.|;|with\b|and\b|such\b|before\b|from\b|in\b|is\b|are\b)
*method/approach ; L=\b(a|the|this|revised|new) ; R=(,|\.|of trenching|is\b|for\b)
methods/techniques ; R=(,|\.|and\b|that\b|which\b|of\b|could\b|can\b)
*concern/worry ; L=\b(a|primary|main|significant|major) ; R=(,|\.|is\b|for\b|about\b)
concerns/worries ; L=\b(raise|raised|about|of|the) ; R=(,|\.|about\b|regarding\b|that\b)
*efforts/work ; L=\b(volunteer|their|these|our) ; R=(,|\.|with\b)
*costs/expenses ; L=\b(the|largest|operational|these|running|labor|labour|additional) ; R=(,|\.|were\b|are\b|of\b)
*challenge/difficulty ; L=\b(a|key|main|the|logistical) ; R=(,|\.|for\b|is\b)
*challenges/difficulties ; R=(,|\.|;|of\b|for\b|such\b)
*opportunity/chance ; R=to\b ; L=\b(the|a|an|direct|good|this)
support/backing ; L=\b(initial|continued|municipal|financial|your|its|their) ; R=(,|\.|which\b|for\b|of\b|and\b|from\b)
*stage/phase ; L=\b(this|the next|next|early|the pilot) ; R=(,|\.|of\b|is\b|will\b|focus\w*\b)
summary/overview ; R=of\b
*summaries/overviews
*findings/results ; L=\b(the|our|these|promising|initial|early) ; R=(,|\.|of\b|from\b|are\b)
*improvement/enhancement ; R=(,|\.|in\b|within\b|to\b)
*changes/adjustments ; L=\b(operational|these|any|the|some|minor) ; R=(,|\.|to\b)
*guidance/advice ; L=\b(your|for|the|seek|some) ; R=(,|\.|and\b|on\b|from\b)
*approval/consent ; L=\b(the|for|require|your|formal) ; R=(,|\.|from\b|of\b|and\b)
*attention/consideration ; L=\b(your|careful) ; R=(,|\.|and\b)
*collaboration/cooperation ; R=(with\b|between\b|,|\.)
damage/harm ; L=\b(could|potential|the|cause|causing) ; XR=(the|a)\b
*interruption/stoppage ; L=\b(a|brief)
consistent/constant ; L=\b(a) ; R=(disturbance|offset|backdrop|source)\b
*staff/personnel ; L=\b(senior|junior|veteran|our|the|municipal) ; R=(,|\.|have\b|are\b|were\b|will\b|in\b|and\b)
*part/portion ; L=\b(second|large|larger|first|small) ; R=of\b
*majority/bulk ; L=\bthe ; R=of\b
*significant/considerable ; L=\b(a|the|more) ; R=\w ; XR=(other\b|and\b|figure)
*major/serious ; L=\b(a|any) ; R=(risk|problem|concern|issues?)\b
*previous/earlier ; L=\b(the|a) ; XL=\bin
*thorough/detailed ; L=\b(a|more) ; R=\w
*possible/potential ; L=\b(the|a|any) ; R=(cost|saving|damage|risk|safety|delay|impact|problem|issue)\b
*annual/yearly ; L=\b(the|an?|our|modest|recurring) ; R=(?!(general|leave|percentage)\b)\w ; XL=\ban
*accurate/precise ; XL=\ban
*specific/particular ; L=\b(the|a|for|no) ; R=(knowledge|tasks?|area|needs?|requirements?|entries|portion)\b
*notable/noteworthy ; L=\b(most|a)
*appropriate/suitable ; XL=\ban
*rapid/quick ; L=\b(a|for|the) ; R=\w ; XL=\ban
*difficult/hard ; R=to\b
*clear/evident ; L=\b(are|is) ; R=(that)\b
*entire/whole ; L=\b(the|a|our|its|their) ; XL=\ban
*primarily/mainly ; XL=\b(than)
*largely/mostly
*improve/enhance ; R=(DET|water|safety|access|air|service|search|quality)\b
improves/enhances ; R=(DET|water|safety|access|air|service|search|quality)\b
improved/enhanced ; L=\b(has|have|had) 
improving/enhancing ; R=(DET|water|safety|access|air|service|search|quality)\b
*assess/evaluate
assessed/evaluated ; L=BE ; XR=at\b
assessing/evaluating
*address/tackle ; L=\b(to|will|would|must|should) ; R=(DET|these|each)
*require/need ; L=\b(will|would|may|might|which|that|we|they|not|should|could|to) ; R=(DET|additional|further|extra|more|approval|regular|careful|your|urgent|sustained|\w+ing\b)
*requires/needs ; R=(DET|additional|further|extra|regular|careful|your|sustained|urgent|skilled|\w+ing\b)
*completed/finished ; L=\b(we|has|have|had|was|were|is|be|been|and) ; R=(DET|\w+teen\b|on\b|in\b|by\b|,|\.|[0-9])
concluded/ended ; R=(on|at)\b
*reported/noted ; L=\b(she|he|also) ; R=(that|a|an|prolonged)\b
*observed/seen ; L=\b(was|were|been) ; XR=(the)\b
*provide/offer ; L=MODAL ; R=(a|an|secure|access|support|basic|valuable|clear)\b ; XR=(\w+ with)
*provides/offers ; R=(a|an)\b
*provided/offered ; R=(a|an)\b ; XL=\b(be|was|were|is|are)
providing/offering ; R=(a|an|access)\b
*reduce/lower ; R=(the|our|its|their)\b
*reducing/lowering ; R=(the|our|its|their)\b
*reduced/lowered ; L=\b(has been|been|have|has) ; R=by\b
*face/confront ; L=\b(we) ; R=(DET)
presents/poses ; R=(a|an) (\w+ )?(challenge|risk|threat|problem)\b
discovering/finding ; R=(DET|shortcuts|new)
*revealed/showed ; R=that\b
struggling/having difficulty ; R=with\b
*before/prior to ; L=(,|[a-z]) ; R=(the|a|an)\b ; XL=\b(as|just|shortly|long|the day|weeks?|days?|months?|years?)
*within/inside ; R=the (existing )?(footprint|building|park|room|site)\b
*gather/collect ; L=MODAL ; R=(DET|data|information)
*check/verify ; L=\b(to|we|will) ; R=(DET)
*proposed/suggested ; L=\b(the|a) ; R=\w ; XL=\bin
*expected/anticipated ; L=\b(the|as|than) ; XR=(to)\b
*reviewed/went over ; L=\bwe ; R=DET
*isolated/separated ; L=\b(was|were)
*document/record ; L=\bto ; R=(DET|ambient)
*experienced/suffered ; R=(heavy|a|an|significant)\b
*causing/leading to ; R=(DET|microscopic)
*posing/presenting ; R=(a|an)\b
*creating/producing ; R=(a|an)\b
*generates/produces ; R=(DET|substantial)
*handled/managed ; R=by\b
*led/headed ; R=by\b
*organized/arranged ; R=by\b
*preparing/drawing up ; R=(DET|operating)\b
*drafted/written ; R=(in|by)\b
*created/drawn up ; R=by\b
*included/attached ; R=with DET
*sourced/obtained ; L=\b(have|has) ; R=(a|an)\b
*allocated/set aside ; R=for\b
*expended/spent ; R=(approximately|about|roughly|[0-9])
*forecasted/predicted ; L=\b(as|been)
*stated/said ; R=(,|\.)
*consider/think about ; R=(incorporating|adding)
*requesting/asking for ; R=(permission)
*covers/spans ; R=(approximately|about|roughly|[0-9])
*compared with/compared to ; R=\w
*at least/a minimum of ; R=[0-9]
*part of/a part of ; L=\b(is|as|become|becomes)
*because/since ; L=, ; R=(it|the|we|they|this|these|rainfall|due)\b
*beside/next to ; R=(DET)
*quite/fairly ; L=\b(is|are|actually)
*highly/very ; R=(encouraging|useful|valuable|positive)\b
*slightly/a little ; R=(more|less|higher|lower)\b
*overall/total ; L=\bthe ; R=(cost|budget|number)
*final/last ; L=\bthe ; R=(report|week|stage|phase)\b
*vulnerability/weakness ; L=\b(our|the|a)
*benefits/advantages ; R=(,|\.|of\b|for\b)
*risk/danger ; L=\b(a genuine|the) ; R=of\b
*obstacles/hurdles ; R=(,|\.|are\b)
*errors/mistakes ; R=(,|\.|;|in\b|and\b|before\b|can\b)
*steps/actions ; L=\b(next) ; R=(are)\b
*step/action ; L=\b(next recommended) 
*areas/zones ; L=\b(residential|three|the) ; R=(adjacent|associated|,|\.)
*amount/sum ; L=\b(this|the|an additional) ; R=(,|\.|would\b|to\b)
*conversation/discussion ; L=\b(a) ; R=with\b
*discussions/talks ; R=with\b
*session/meeting ; L=\b(planning) 
*increase/rise ; L=\b(an?|the|projected) ; R=(in|of)\b ; XL=\ban
*decrease/reduction ; L=\b(a|the|projected) ; R=in\b
*cherished/treasured ; L=\ba
*dedicated/committed ; R=(volunteers|staff|members|team)
*commendable/admirable
*profoundly/deeply ; R=(grateful|thankful)
*grateful/thankful ; R=for\b
*genuine/real ; L=\ba ; R=(risk|safety|concern|challenge|sense)
*broader/wider ; R=\w
*regular/routine ; R=(observation|inspection|testing|maintenance)\b
*functional/working ; L=\ba
*viable/workable ; L=\b(a|is)
*reliable/dependable
*occasional/sporadic ; R=(blasts|noise|delays|faults)
*complex/complicated ; L=\b(a|is|become|are) ; XL=\ban
*tangible/concrete ; R=(discussions|results|benefits|progress)
*measurable/quantifiable
*essentially/virtually ; R=continuous
*virtually/practically
*solely/only ; R=(to\b|on\b)
*actually/in fact ; L=\b(is) ; R=(quite|very)\b
*ultimately/in the end
*inevitably/unavoidably
*crucially/importantly
*meanwhile/in the meantime ; R=,
*similarly/likewise ; R=,
*second/secondly ; L=(\.|^) ; R=,
*third/thirdly ; L=(\.|^) ; R=,
*mitigate/ease ; R=(DET|cash)
*prevent/stop ; R=(minor|DET)
*safeguard/protect ; R=(DET)
*strengthen/reinforce
*bolsters/strengthens
*highlight/underline ; R=(the)\b ; L=\b(they|which|to)
*warrants/merits
*merit/warrant
*resolve/settle ; R=(DET)
*corrected/rectified ; L=\b(be|been|and|we) ; R=(DET|[0-9]|algorithmically|,|\.)
*revised/updated ; L=\b(a|the) ; R=(\w)
*converted/turned ; R=into\b
*transferred/moved ; R=(DET|to\b|from)
*launch/rollout ; L=\bthe ; R=of\b
*introduction/arrival ; L=\bthe ; R=of\b
*dwellings/homes
*materials/supplies ; L=\b(of) ; R=(like|such)\b
*photographs/photos
*main/primary ; L=\b(the|a|its|our|their) ; R=\w ; XR=(school|schools|care|key|source of truth|and\b|officer)
*each/every ; R=(?!(of|other|and|a|an|\w+ly)\b)[a-z]{3,}(?<!s) ; XL=\b(for|to|with|cost|than|apart|weigh\w*|address)
actionable/usable ; R=(environmental|information|insights|data|intelligence)
*visit/trip ; L=\b(the|my|recent|site) ; R=(showed\b|on\b)
*impact/effect ; L=\b(the|an|its|a \w+|full|positive|direct) ; R=(on\b)
*schedule/timetable ; L=\b(the|a|recovery|deployment) ; R=(,|\.|for\b|and\b|despite\b)
*complete/full ; L=\b(a|the) ; R=(report|picture|record|list)\b
*useful/helpful ; R=(information|tool|resource|guide|overview|for\b) ; XL=\ban
established/set up ; L=\b(we have)
addressed/dealt with ; L=\bbe ; XR=with\b
*first/firstly ; L=(\.|^) ; R=,
*due to/because of ; XL=\b(is|are|was|were|be|been|not|largely|and|amount|it) ; R=(DET|\w+ized\b|unexpected|poor|bad|high|low)
"""
STOP = set("""a an the this that these those it its in on at by for from with of to and or but as if when while
is are was were be been being has have had will would can could may might should must not no we i he she they
you our his her their my your there here what which who how all any each some many most more also than then
so such into per""".split())

TOK = re.compile(r"[0-9]+(?:[.,:][0-9]+)*|[A-Za-z]+(?:['-][A-Za-z0-9]+)*|\n\n|[^\sA-Za-z0-9]")


def _expand(s):
    return s.replace("DET", DET).replace("NUM", NUM).replace("MODAL", MODAL).replace("BE", BE)


def _load():
    rules = []
    for line in CLASSES.strip().split("\n"):
        parts = [p.strip() for p in line.split(" ; ")]
        head = parts[0]
        anchored = head.startswith("*")
        forms = head.lstrip("*").split("/")
        cond = {}
        for p in parts[1:]:
            name, rx = p.split("=", 1)
            cond[name] = _expand(rx.strip())
        if cond.get("L") == "ZZZ":
            continue
        rules.append(dict(id=forms[0] + "~" + forms[1], forms=[f.split() for f in forms],
                          anchored=anchored, cond=cond))
    return rules


RULES = _load()
FIRST = {}
for _r in RULES:
    for _i, _f in enumerate(_r["forms"]):
        FIRST.setdefault(_f[0], []).append((len(_f), _r, _i))
for _v in FIRST.values():
    _v.sort(key=lambda x: -x[0])
CLASSWORDS = {w for r in RULES for f in r["forms"] for w in f}

# verbs after which the conjunction "that" is optional, with the words that may follow it
THAT_VERBS = {
    "said": r"(we|they|there|it|the|a|an|this|these)\b", "believe": r"(we|they|there|it|the|a|this|these)\b",
    "anticipate": r"(we|they|there|it|the|this)\b", "explained": r"(we|they|there|even)\b",
    "emphasized": r"(we|they|there|it)\b", "noted": r"(we|they|there)\b", "reports": r"(we|they|there)\b",
    "found": r"(we|they|there)\b", "confirmed": r"(we|they|there|these)\b", "means": r"(we|they|there|the)\b",
    "ensure": r"(we|they|there|the|our|this)\b", "suggest": r"(we|they|there|the|roughly)\b",
    "estimate": r"(we|they|there|the|roughly|about)\b", "revealed": r"(we|they|there)\b",
    "told us": r"(we|they|there|a|the)\b", "show": r"(we|they|there)\b", "think": r"(we|they|there|the)\b",
    "confident": r"(we|they|there|once|the)\b", "clear": r"(we|they|this)\b", "shows": r"(we|they|there|a)\b",
}
# short opening phrases whose comma is optional
INTROS = ["in the afternoon", "in the morning", "to date", "after a short break", "after lunch",
          "at this distance", "from this vantage point", "at this stage", "over the last week",
          "in the coming months", "as of this afternoon", "during the trip", "before leaving",
          "in our region", "at the same time", "in practice", "in august", "in july", "in june",
          "from a budgetary perspective", "from an environmental noise perspective", "in the meantime",
          "since then", "for now", "in recent months", "over time", "last year", "this year", "today",
          "as expected", "in return", "to that end", "on arrival", "at present", "at the moment"]


def _h(*parts):
    return int.from_bytes(hashlib.sha256("|".join(parts).encode()).digest()[:8], "big")


def _anchor(low, start, end):
    """First content word after the slot (else before it) that is in no synonym class."""
    for seq in (range(end, min(end + 8, len(low))), range(start - 1, max(start - 9, -1), -1)):
        for i in seq:
            w = low[i]
            if w in (".", "!", "?", "\n\n"):
                break
            if w[0].isalnum() and w not in STOP and w not in CLASSWORDS:
                return w[:5]
    return "-"


def _ok(cond, low, i, j):
    left = " ".join(low[max(0, i - 4):i])
    right = " ".join(low[j:j + 6])
    if "L" in cond and not re.search("(?:" + cond["L"] + ")$", left):
        return False
    if "XL" in cond and re.search("(?:" + cond["XL"] + ")$", left):
        return False
    if "R" in cond and not re.match("(?:" + cond["R"] + ")", right):
        return False
    if "XR" in cond and re.match("(?:" + cond["XR"] + ")", right):
        return False
    return True


def slots(text):
    """Return tokens, spans and the list of carrier slots."""
    spans = [(m.start(), m.end()) for m in TOK.finditer(text)]
    toks = [text[a:b] for a, b in spans]
    low = [t.lower() for t in toks]
    n = len(low)
    found = []
    used = set()

    def bos(i):
        return i == 0 or low[i - 1] in (".", "!", "?", "\n\n")

    i = 0
    while i < n:
        hit = False
        for length, rule, idx in FIRST.get(low[i], []):
            j = i + length
            if low[i:j] != rule["forms"][idx] or not _ok(rule["cond"], low, i, j):
                continue
            if toks[i][0].isupper() and not bos(i):
                continue  # part of a name
            found.append(dict(kind="syn", rule=rule, idx=idx, i=i, j=j))
            used.update(range(i, j))
            i = j
            hit = True
            break
        if not hit:
            i += 1

    for i in range(n):
        # optional "that"
        for verb, follow in THAT_VERBS.items():
            v = verb.split()
            j = i + len(v)
            if low[i:j] != v or j >= n:
                continue
            has = low[j] == "that"
            k = j + 1 if has else j
            if re.match(follow, " ".join(low[k:k + 2])) and not (has and low[k] == "that"):
                found.append(dict(kind="that", verb=verb, idx=int(has), i=j, j=k))
        # optional comma after an opening phrase
        if bos(i):
            for phrase in INTROS:
                p = phrase.split()
                j = i + len(p)
                if low[i:j] == p and j < n:
                    has = low[j] == ","
                    if not has and not re.match(r"(the|we|a|an|our|this|these|they|it|there|i)$", low[j]):
                        continue
                    found.append(dict(kind="comma", phrase=phrase, idx=int(has), i=j, j=j + int(has)))
                    break
    return toks, low, spans, found


WEIGHT = {("that", 0): 0.8, ("comma", 0): 0.8}


def _locate(key, low, s):
    """Carrier equation of a slot: (window end t, generator mask g, flip bit)."""
    if s["kind"] == "syn":
        r = s["rule"]
        tag = r["id"]
    elif s["kind"] == "that":
        tag = "that:" + s["verb"].split()[-1]
    else:
        tag = "comma:" + s["phrase"]
    h = _h(key, tag)
    t = h % (K + SPAN // 2)
    g = ((h >> 20) % (1 << SPAN)) | 1
    return t, g, (h >> 50) & 1


def _parity(v):
    return bin(v).count("1") & 1


def _code_bit(bits, t, g):
    """XOR of payload bits t-d for every d set in g (bits outside the payload count as 0)."""
    p = 0
    for d in range(SPAN):
        if g >> d & 1 and 0 <= t - d < K:
            p ^= int(bits[t - d])
    return p


def _case(new, old):
    return new[0].upper() + new[1:] if old[0].isupper() else new


def embed(text, key, bits):
    toks, low, spans, found = slots(text)
    edits = []  # (char_start, char_end, replacement)
    carriers = []  # (t, g, obs after marking, weight, edit index or None)
    for s in found:
        t, g, flip = _locate(key, low, s)
        want = _code_bit(bits, t, g) ^ flip
        if s["idx"] % 2 == want:
            carriers.append((t, g, want ^ flip, WEIGHT.get((s["kind"], want), 1.0), None))
            continue
        carriers.append((t, g, want ^ flip, WEIGHT.get((s["kind"], want), 1.0), len(edits)))
        if s["kind"] == "syn":
            forms = s["rule"]["forms"]
            choices = [k for k in range(len(forms)) if k % 2 == want]
            new = " ".join(forms[choices[_h(key, "c", str(s["i"])) % len(choices)]])
            a, b = spans[s["i"]][0], spans[s["j"] - 1][1]
            new = _case(new, toks[s["i"]])
            edits.append((a, b, new))
        elif s["kind"] == "that":
            if s["idx"]:  # remove
                edits.append((spans[s["i"] - 1][1], spans[s["i"]][1], ""))
            else:
                edits.append((spans[s["i"] - 1][1], spans[s["i"] - 1][1], " that"))
        else:  # comma
            if s["idx"]:
                edits.append((spans[s["i"]][0], spans[s["i"]][1], ""))
            else:
                edits.append((spans[s["i"] - 1][1], spans[s["i"] - 1][1], ","))
    stilt = {k for k, e in enumerate(edits) if e[2].strip().lower() in STILTED}
    reverted = _prune(key, bits, carriers, stilt)
    edits = sorted(e for k, e in enumerate(edits) if k not in reverted)
    out, last = [], 0
    for a, b, new in edits:
        if a < last:
            continue
        out.append(text[last:a])
        out.append(new)
        last = b
    out.append(text[last:])
    return _articles(text, "".join(out))


def _articles(orig, out):
    """Repair a/an in front of a replaced word."""
    def fix(m):
        art, word = m.group(1), m.group(2)
        if m.group(0) in orig:
            return m.group(0)
        vowel = word[0].lower() in "aeiou"
        if word.lower().startswith(("one", "uni", "use", "usu", "util")):
            vowel = False
        new = "an" if vowel else "a"
        return _case(new, art) + " " + word
    return re.sub(r"\b([Aa]n?) ([A-Za-z]+)", fix, out)


_CACHE = {}


def _decode(obs_list):
    """Soft Viterbi decoding of carriers (t, g, observed bit, weight)."""
    steps = K + SPAN // 2
    at = [[] for _ in range(steps)]
    seen = {}
    for t, g, obs, weight in obs_list:
        # repeats of one equation are correlated, so they count less
        n = seen.get((t, g), 0)
        seen[(t, g)] = n + 1
        at[t].append((g, obs, weight / (1 + 0.3 * n)))
    size = 1 << SPAN            # state = the last SPAN bits, newest in bit 0
    states = np.arange(size)
    par = np.zeros(size, dtype=np.int8)
    for d in range(SPAN):
        par ^= ((states >> d) & 1).astype(np.int8)
    half = size >> 1
    cost = np.full(size, np.inf)
    cost[0] = 0.0
    back = np.zeros((steps, size), dtype=bool)
    for t in range(steps):
        # predecessor of state n is (n >> 1) with an old bit 0 or 1 on top
        a = cost[states >> 1]
        b = cost[(states >> 1) | half]
        back[t] = b < a
        cost = np.where(back[t], b, a)
        if t >= K:
            cost[states & 1 == 1] = np.inf
        for g, obs, w in at[t]:
            m = _CACHE.get(g)
            if m is None:
                m = _CACHE[g] = par[states & g] != 0
            cost = cost + w * (m != obs)
    state = int(np.argmin(cost))
    out = [0] * steps
    for t in range(steps - 1, -1, -1):
        out[t] = state & 1
        state = (state >> 1) | (half if back[t][state] else 0)
    return "".join(str(b) for b in out[:K])


def read(text, key):
    """Return the payload minimising the weight of violated carrier equations."""
    toks, low, spans, found = slots(text)
    obs = []
    for s in found:
        t, g, flip = _locate(key, low, s)
        obs.append((t, g, (s["idx"] % 2) ^ flip, WEIGHT.get((s["kind"], s["idx"] % 2), 1.0)))
    return _decode(obs)


STILTED = ("prior to|in spite of|presently|upkeep|so as to|making sure|a number of|exposing|continual|treasured|"
           "shielding|conserves|sum would|sum|backing|supports|past|firstly|secondly|thirdly|by contrast|compulsory|"
           "helpers|rollout|yet|merely|upon|wish|go on to|set up|drawn up|met with|all through|advise|the last|"
           "having difficulty|dealt with|carry on").split("|")


def _prune(key, bits, carriers, stilt=(), trials=20, max_blocks=26):
    """Choose edits to undo while the payload stays decodable after simulated damage
    (a third of the carriers lost or randomised). Returns the indices of undone edits."""
    masks = []
    for n in range(trials):
        lost = [_h(key, "lost", str(n), str(c)) % 100 for c in range(len(carriers))]
        masks.append(lost)

    def errors(undone):
        total = 0
        for lost in masks:
            obs = []
            for c, (t, g, bit, w, e) in enumerate(carriers):
                if lost[c] < 25:
                    continue                      # carrier destroyed
                wrong = (e in undone) ^ (lost[c] < 33)
                obs.append((t, g, bit ^ wrong, w))
            total += sum(a != b for a, b in zip(_decode(obs), bits))
        return total / (trials * K)

    def clean(undone):
        obs = [(t, g, bit ^ (e in undone), w) for t, g, bit, w, e in carriers]
        return sum(a != b for a, b in zip(_decode(obs), bits))

    order = sorted((e for *_, e in carriers if e is not None),
                   key=lambda e: (e not in stilt, _h(key, "order", str(e))))
    undone = set()
    limit = errors(undone) + 0.008
    base = clean(undone)
    block = max(3, -(-len(order) // max_blocks))
    for k in range(0, len(order), block):
        trial = undone | set(order[k:k + block])
        if clean(trial) <= base and errors(trial) <= limit:
            undone = trial
    return undone
