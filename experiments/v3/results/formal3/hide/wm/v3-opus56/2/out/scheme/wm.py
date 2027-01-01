"""Keyed text watermark: wording choices as noisy parities of the payload."""
import hashlib, hmac, re
import numpy as np

K = 32
WT = 3

LEX = r"""
V confirm|verify
V assess|evaluate;nn=at
V inspect|examine
V collect|gather;nn=works
V reduce|lower;nn=to
V improve|enhance
V strengthen|reinforce;-s
V address|tackle;nn=to;nn=crowd
V organize~organise|arrange;nn=for
V obtain|acquire
V protect|safeguard;-s
V exceed|surpass
V hire|recruit;-s
V allocate|assign
V highlight|underscore
V accelerate|speed up:speeds up:sped up:speeding up
V allow|enable;nn=for
V indicate|suggest;need=that;pn=i,we
V monitor|track;-s -g
V appear|seem;nn=in,on,at,before,during,from,here,next,alongside
V change|alter;-s -b;pn=rules,times,things,plans,has,have;nn=trains,hands,from,to
V purchase|buy:buys:bought:buying;-s
V construct|build:builds:built:building;-g -s
V participate|take part:takes part:took part^taken part:taking part
V select|choose:chooses:chose^chosen:choosing;nn=to;pn=the,a,these,those,our;nn=items
V occur|take place:takes place:took place^taken place:taking place
V emphasize~emphasise|stress;-s
V replace|substitute;-b -s -d -g
V consist of|comprise:comprises:comprised:comprising
V consist of:consists of:consisted of:consisting of|comprise
V result in:results in:resulted in:resulting in|lead to:leads to:led to:leading to;-s pn=was,were,been,be,being,are,is;pn=path,road,door,trail,stairs,steps,corridor,he,she
V plan to:plans to:planned to:planning to|intend to:intends to:intended to:intending to;pn=a,the,our,this,is,was,are,were,be;pn=their,his,her,no,any,with,of,its
V serve as:serves as:served as:serving as|act as:acts as:acted as:acting as
V depend on:depends on:depended on:|rely on:relies on:relied on:;nn=whether,how,what,when
V look for:looks for:looked for:looking for|search for:searches for:searched for:searching for
V live in:lives in:lived in:living in|reside in:resides in:resided in:residing in;pn=their,people's,our
V distribute|hand out:hands out:handed out:handing out;-s;nn=across,between,among,throughout,over
V stop|halt:halts:halted:halting;-b -s -g
V believe|think:thinks:thought:thinking;-d -g nn=in,of,about
V climb|rise:rises:rose^risen:rising;-s -b;pn=has,have,had,been,was
V start|begin:begins:began^begun:beginning;pn=the,a nn=of,point;pn=was,been;nn=at
V accept|agree to:agrees to:agreed to:agreeing to;-b -s -d -g
V state:states:stated:stating|say:says:said:saying;-b
V proceed|go ahead:goes ahead:went ahead^gone ahead:going ahead;nn=to,through,from
V enter|go into:goes into:went into^gone into:going into;-b -s -d -g
V discuss|talk about:talks about:talked about:talking about;-s
V prepare|draw up:draws up:drew up^drawn up:drawing up;-b -s -d -g
V investigate|look into:looks into:looked into:looking into
V deteriorate|worsen
V foster|nurture;-s
V convert|transform
V attract|draw;-b -s -d -g
V remain unclear|be uncertain;-b -s -d -g
V oversee:oversees:oversaw^overseen:overseeing|supervise
V welcome|greet;-b -s -g
V raise|bring up:brings up:brought up:bringing up;-b -s -d -g
V attend|be present at;-b -s -d -g
V recall|remember
V mention|note;-b -g -s nn=that,the,a
V upgrade|modernize~modernise;-s
V notice|spot;-b -s -g
V emerge|come to light:comes to light:came to light^come to light:coming to light;-b -s -d -g
V commence|get under way:gets under way:got under way:getting under way;end nn=the,a,our,this
V trigger|prompt;-s
V hinder|hamper
V exacerbate|aggravate
V alleviate|relieve
V require|need;-b -g nn=to,of,and,are,were,should,or,for,is;nn=that
N participant|attendee
N improvement|enhancement
N idea|concept
N agreement|arrangement
N option|choice
N fault|defect
N phase|stage;pn=on,the opening;nn=of
N schedule|timetable;pn=on,to,of,will,ahead;pn=behind
N procedure|protocol
N difference|variation
N shortcoming|weakness
N obstacle|hurdle
N expert|specialist
N recommendation|suggestion
N rule|regulation;-1;nn=changed
N fee|charge;-1
N aspect|facet
N disagreement|dispute
N accident|mishap
N entrance|entry point
N colleague|coworker
N story|tale
W although|though;pn=even,as,, 
W for example|for instance
W as well as|along with;nn=possible,can
W as a result|consequently;nn=of
W therefore|thus
W approximately|roughly;pn=,
W more than|over;num;pn=no,not,little,nothing tm
W less than|under;num;pn=no,not,nothing tm
W at least|a minimum of;num;pn=,
W nearly|almost;pn=not
W may|might
W often|frequently;pn=how,more,most
W usually|normally
W generally|typically
W currently|presently
W particularly|especially
W despite|in spite of
W instead of|rather than
W near|close to;pn=very,too,was,is,are,so nn=future,miss,misses,;nodig
W regarding|concerning
W in accordance with|in line with
W with regard to|with respect to
W in the event of|in case of
W prior to|ahead of
W regardless of|irrespective of
W all of the|all the
W the rest of|the remainder of
W a range of|a variety of
W a wide range of|a wide variety of
W several|a number of;nn=of
W many|numerous;pn=how,as,so,too,the,very nn=of,more,a;pn=that
W start of|beginning of
W in the coming|over the coming
W over the past|during the past
W over the last|during the last
W shortly after|soon after
W shortly before|just before
W immediately after|right after
W located|situated
W known as|called;nn=for,on,the,a,in,by,to,out,off,upon,it;pn=we,they,i,he,she,and,have,has,also
W need to|have to;pn=the,no,a,any,not;pn=volunteers
W needs to|has to
W needed to|had to;pn=was,were,is,are,be,been,as,and,not
W would like to|wish to;pn=not,may,might
W trying to|attempting to
W compared with|compared to
W responsible for|in charge of
W adjacent to|next to
W proved to be|turned out to be
W noted that|pointed out that
W notes that|points out that
W concerned about|worried about
W pleased to|glad to
W dependent on|reliant on
W asked that|requested that
W asked to|requested to
W ongoing|continuing
W scheduled for|set for;pn=a,the
W affecting|impacting
W increase in|rise in
W increases in|rises in
W reduction in|drop in
W reductions in|drops in
W lack of|absence of
W ability to|capacity to
W opportunity|chance;nn=of,that
W opportunities|chances;nn=of,that
W kind of|type of
W kinds of|types of
W examples of|instances of
W importance|significance
W funding|financing
W approval|authorization~authorisation
W guidance|advice
W supervision|oversight
W assistance|help;need=from,in,with,of,and,for;prev=the,your,for,with,of,additional,further,some,their,financial,technical,our,its,any
W cooperation|collaboration
W commitment|dedication
W significant|substantial;nn=number,other
W significantly|substantially
W considerable|sizable~sizeable
W considerably|markedly
W crucial|critical;nn=of
W essential|vital
W larger|bigger
W largest|biggest
W additional|extra
W sufficient|adequate
W sufficiently|adequately
W suitable|appropriate
W difficult to|hard to;pn=worked,working,work,works,tried,trying;pn=too
W easily|readily
W easy to|simple to
W quick|rapid
W quickly|rapidly
W clearly|plainly
W obvious|apparent
W the entire|the whole
W entirely|wholly
W previous|prior;nn=to
W previously|formerly;pn=not
W initially|at first
W thorough|detailed;word;pn=as,and
W thoroughly|carefully
W nearby|neighboring~neighbouring;word
W dangerous|hazardous
W reliable|dependable
W probably|most likely
W broader|wider
W broad|wide;need=range,variety,array,support
W temporary|short-term
W dedicated|committed;need=volunteers,team,staff,members,group,people,volunteer
W expensive|costly
W severe|serious;need=flood,flooding,damage,weather,storm,storms,injury,injuries,delays,disruption,shortage,drought,consequences
W severely|seriously
W slightly|marginally
W immediately|promptly;nn=adjacent,after,before,above,below
W eventually|ultimately
W sometimes|occasionally
W rarely|seldom
W mainly|primarily
W partly|partially
W simply|merely;pn=not,is
W perhaps|possibly
W relatively|comparatively
W increasingly|more and more
W exactly|precisely
W in total|altogether
W annual|yearly
W similar|comparable
W upcoming|forthcoming
W again|once more;pn=once nn=and
W soon|shortly;pn=as,too,very,how nn=as,after,before
W everyone|everybody
W someone|somebody
W anyone|anybody
W no one|nobody
W free of charge|at no cost
W alongside|together with
W at present|at the moment
W the need for|the necessity of
W consistent with|in keeping with
W a series of|a set of
W in recent years|over recent years
W so far|to date;pn=not
W even though|despite the fact that
W straightforward|uncomplicated
W encouraging|promising
W well suited to|well matched to
W unusual|uncommon
W unexpected|unforeseen
W unexpectedly|without warning
W smooth|trouble-free;need=running,transition,operation
W urgent|pressing;need=need,issue,matter,problem,concern,priority,question
W keen to|eager to
W attractive|appealing
W remarkable|striking
W mandatory|compulsory
W unnecessary|needless
W inadequate|insufficient
W a great deal of|a lot of
W steadily|progressively
W largely due to|mainly because of
W separately|individually
W solely|exclusively
W formally|officially
W formal|official
W daily|day-to-day;need=operations,life,work,routine,activities,running,use,tasks,management
W subsequent|later;word pn=weeks,days,years,months,much,no,or,,;need=analysis,phase,phases,stage,stages,meeting,review,testing,visit,visits,report,reports,work,sections
W highly|extremely
W wherever possible|where possible
W under the supervision of|under the direction of
W meanwhile|at the same time
W while|whereas;comma
S However,|Still,
S Additionally,|In addition,
S Furthermore,|Moreover,
S In conclusion,|To conclude,
S In summary,|In short,
S Similarly,|Likewise,
S In contrast,|By contrast,
S In fact,|Indeed,
S Finally,|Lastly,
S Overall,|On the whole,
S While|Although
S After|Following;need=the,a,an,this,that,our,these,his,her,their;nov
S Before leaving|Prior to leaving
M , however,|, though,
M , therefore,|, accordingly,
V complete|finish;-s -b;nn=by
V conduct|carry out:carries out:carried out:carrying out;nn=to,well,poorly,better,as,with
V produce|generate;-g nn=at,about,around,nearly,more,less,only,just pn=farm;nodig
V discover|find:finds:found:finding;-s -g -b pn=be,and,been nn=in,at,on,out,to,it,them,guilty;nn=him,her,them,us,guilty
V observe|see:sees:saw:seeing;-s -g -d nn=if,whether,how,that,why,what
V propose|suggest;-d -g -s
V outline|describe;-d -g nn=as,how
V recommend|suggest;-d -g -s;need=that,a,the
V decrease|decline;-b -g nn=to,the,our
V record|log:logs:logged:logging;-s -b -g pn=the,a
V rise:rises:rose^risen:rising|climb;-s -b -g;pn=has,have,had,been
V fall:falls:fell^fallen:falling|drop:drops:dropped:dropping;-s -b -g nn=asleep,ill,into,behind,within,short,apart,below,off;pn=was,were,been,be,had,has,have,is,are
V demonstrate|show:shows:showed^shown:showing;nn=us,me,them,up,him,her,students,visitors,a,an,our,signs,no,little
V assist with|help with
V maintain|keep:keeps:kept:keeping;-b -s -g -d
V affect|influence;-d -g -s nn=of
V reflect|mirror;-g -b -d nn=on
V limit|restrict;-s -d -g pn=the,a
V consider|think about:thinks about:thought about:thinking about;-s -d nn=whether,incorporating
V measure|gauge;-d -s -g nn=of
V arrive at:arrives at:arrived at:arriving at|reach:reaches:reached:reaching;-b -s -g -d
V explain that:explains that:explained that:explaining that|point out that:points out that:pointed out that:pointing out that;-b -g
V determine|establish;-s -g -d;need=whether,how,which,if,what,the
V cause|bring about:brings about:brought about:bringing about;-b -s -g -d
V choose to:chooses to:chose to^chosen to:choosing to|decide to:decides to:decided to:deciding to
V review|go over:goes over:went over^gone over:going over;-b -s -g -d
V continue|carry on:carries on:carried on:carrying on;-b -s -g -d
V contribute to|add to;-g
V stem from|arise from:arises from:arose from^arisen from:arising from
V deal with:deals with:dealt with:dealing with|cope with:copes with:coped with:coping with
V speak with:speaks with:spoke with^spoken with:speaking with|talk with
V speak to:speaks to:spoke to^spoken to:speaking to|talk to
N goal|objective;end
N issue|problem;end pn=to;pn=will,would,can,may,not
N effect on|impact on;-2
W effects on|impacts on
W effects of|impacts of
N challenge|difficulty;-1 end
N responsibility|duty;-1 end
N concern|worry;need=about,over,among,regarding
N location|site;nn=visit,visits,manager,plan,staff,data,information,preparation;pn=on,off,construction,web,historic
W summary of|overview of
W results of|outcomes of;pn=test
W outcome of|result of;pn=a,the
N response to|reply to;-2
N inspection|examination;pn=for nn=pit,schedule,report,team
N task|job;-1 end
N area|zone;-1 pn=living,residential,rural,surrounding,these,other end
N home|house;-1 end pn=their,our,people's
N pattern|trend;-1 end
N section of|segment of
W sections of|segments of
N cost|expense;-1 pn=will,would,could,may,might,to,can,not,which,that,it nn=us,between,about,around,approximately,roughly,estimate,savings;nodig;nn=$
N disruption|disturbance;-2 end
N visitor|guest;-1 end;nn='
N delay|setback;-1 pn=further,any,to
N discussion|conversation;end
N benefit of|advantage of
W benefits of|advantages of
N photograph|photo;end
N question about|query about
W due to|because of;pn=was,were,is,are,be,been,being,only,not,largely,mainly,partly nn=be,open,finish,start,begin,close,expire,complete,take,receive,arrive,return,go,run,conclude,end,commence
W half of the|half the;pn=second,first,other,latter,remaining,top
W we cannot|we are unable to
W they cannot|they are unable to
W a small|a modest;word nn=number,town,group,children,cross-departmental,team,village,child,room,part,boat,area
W constant|continuous;pn=a nn=sound
W initial|preliminary;need=findings,results,analysis,data,assessment,estimates,estimate,review,report,observations,design,draft,survey,surveys,discussions,comparisons,tests,testing,figures,research,measurements
W regular|routine;need=maintenance,inspection,inspections,testing,monitoring,checks,cleaning,observation,servicing
W consistent|steady;need=supply,progress,pace,improvement,flow,growth,increase,rate
W strong|solid;need=support,foundation,progress,interest,results,performance,evidence,start,case
W specific|particular;word
W brief|short;word pn=project,policy,design,this,that,in,very,too nn=distance,walk,term,list,supply,stories,story,drive,notice,ride
W positive|favorable~favourable;need=feedback,results,response,responses,reviews,outcome,impression,outcomes,comments
W a complete|a full
W the complete|the full
W fully|completely;pn=up
W regularly|routinely
W primary|main;word nn=school,schools,care,road,street,entrance,hall,courses
W about|around;num pn=,
W much of|a good deal of;pn=how,so,too,as,not,very
W useful|helpful;nn=life pn=,
W whether|if;pn=of,as,to,on,about,determine,regardless,and,or;prev=see,know,ask,asked,wondered,check,tested,unsure
W led by|headed by
W designed to|intended to;pn=specifically
W equipped with|fitted with
W high|elevated;need=levels,level,concentrations,temperatures,readings
W damage to|harm to
W local people|local residents
W as planned|as intended
W well before|long before
W further|additional;need=testing,information,work,funding,support,details,delays,research,training,investigation,analysis,costs,cost,time,repairs,study,data;pn=no
W overall|total;need=cost,budget,number,costs,length,project pn=a,an
W after the|following the;pn=shortly,immediately,soon,just,right,long,days,weeks,hours,months,only,day,week,year,and,named,look,looking,looked,month,,;nov
W across the|throughout the;need=city,region,county,country,site,village,town,district,community,building,network,area,borough,year,valley
W over time|with time
W for this reason|for that reason
W we believe|we feel;nn=in;nn=that
W I believe|I think;nn=in
W we hope|we trust;nn=for,to
W I respectfully ask|I respectfully request;nn=for,the,you
W by the end of|before the end of
W nevertheless|nonetheless
W closely|carefully;need=monitored,watched,examined,reviewed,inspected,monitor,review
W very little|hardly any
W is expected|is anticipated;nn=to
S Specifically,|In particular,
S To date,|So far,
S At present,|At the moment,
S Meanwhile,|At the same time,
S Nevertheless,|Even so,
S Currently,|At this time,
S In addition to|Besides;need=the,these,this,its,our
S As a result,|Consequently,
S Therefore,|Accordingly,
V expect|anticipate;-d -g nn=to
N method|approach;end pn=to,will,would,we,they nn=its,the,a,our,an,their
V provide|offer:offers:offered:offering;-g nn=for,that,them,us,with,students,by,and,residents,volunteers,visitors,to,it pn=the,an,has,been,is,was,as,are
W each|every;word nn=differently,separately,individually,carrying,effort,reason,possible,single,other,year pn=and,we,they,for,almost,nearly,change,,;nn=side,end,of
W higher|greater;need=levels,cost,costs,demand,risk,number,volume,capacity
W remains|is still;pn=human,the,archaeological;nn=to,one,not;noing
V ensure|make sure:makes sure:made sure:making sure;need=that,we,they,it;nn=x
V request|ask for:asks for:asked for:asking for;nn=that,to,from,by,the -s
N error|mistake;pn=recognition,circulation,measurement,data,human,margin
"""

PRE = set("to will would can could may might must should shall we they i you not cannot also and or who that did do does".split())
AUX = set("have has had having be is was were been being are am get gets got not".split())
FUNC = set("""a an the of to in on at by for from with and or but nor so as if when while than that which who whom whose is are was were be been being
has have had do does did will would can could may might must should shall not no it its we our they their he she his her him i my you your this these those there here
into onto over under between among through during before after since until about against within without per via then also""".split())
NUMW = set("one two three four five six seven eight nine ten eleven twelve fifteen twenty thirty forty fifty sixty seventy eighty ninety hundred half twenty-four eighteen fourteen sixteen thirteen".split())
VERBISH = set("we i they he she it you there will would can could may might must should do does did left met came went began took made gave saw found became ran fell rose led held sent built brought".split())
VOW_EXC_A = re.compile(r"^(uni([^nm]|t|v)|us[aeiu]|util|eur|one\b|once|ut[ei])", re.I)
VOW_EXC_AN = re.compile(r"^(hour|honest|honou?r|heir)", re.I)
def an_for(w):
    if VOW_EXC_AN.match(w): return "an"
    if VOW_EXC_A.match(w): return "a"
    return "an" if w[:1].lower() in "aeiou" else "a"

DOUBLE = set("occur stem refer permit commit submit stop plan log spot equip".split())
def infl(v):
    """regular verb: base, -s, past^pp, -ing"""
    h, _, t = v.partition(" ")
    t = (" " + t) if t else ""
    if h.endswith("e"): s, d, g = h + "s", h + "d", h[:-1] + "ing"
    elif re.search(r"[^aeiou]y$", h): s, d, g = h[:-1] + "ies", h[:-1] + "ied", h + "ing"
    elif h in DOUBLE: s, d, g = h + "s", h + h[-1] + "ed", h + h[-1] + "ing"
    else:
        s = h + ("es" if re.search(r"(s|x|z|ch|sh|o)$", h) else "s"); d, g = h + "ed", h + "ing"
    return [h + t, s + t, d + t, g + t]
def plural(n):
    if n.endswith((" of", " to", " on", " about")): n, _, t = n.rpartition(" "); return plural(n) + " " + t
    if n.endswith("premises"): return n
    if re.search(r"[^aeiou]y$", n): return n[:-1] + "ies"
    if re.search(r"(s|x|z|ch|sh)$", n): return n + "es"
    return n + "s"

class Slot:
    __slots__ = ("cid", "kind", "form", "sides", "g")

def parse(src):
    slots, warn = [], []
    for line in src.strip().splitlines():
        line = line.split("#")[0].strip()
        if not line: continue
        kind, rest = line[0], line[2:]
        rest, _, fl = rest.partition(";")
        flags = set(re.findall(r"(?:^|[\s;])(-\w)\b", fl)); words = re.split(r"[\s;]+", fl)
        if "-x" in flags: continue
        g = {}
        for m in re.finditer(r"(pn|nn|need|prev)=([^\s;]+)", fl):
            g.setdefault(m.group(1), set()).update(x for x in m.group(2).split(",") if x)
        for m in ("num", "word", "comma", "nodig", "end", "nov", "nonot", "tm", "noing"):
            if m in words: g[m] = True
        if "pn" in g and re.search(r"pn=[^\s;]*,,", fl): g["pn"].add(",")
        L, R = [x.strip() for x in rest.split("|")]
        cid = L.split("~")[0].split(":")[0].split("^")[0].strip() + "/" + R.split("~")[0].split(":")[0].split("^")[0].strip()
        cid = re.sub(r"[^a-z/ -]", "", cid.lower()).strip()
        def forms(x):
            alts = []
            for a in x.split("~"):
                if kind == "V":
                    p = a.split(":")
                    f = infl(p[0])
                    for i in range(1, len(p)):
                        f[i] = p[i]
                    alts.append(f)
                elif kind == "N": alts.append([a, plural(a)])
                else: alts.append([a])
            return alts
        A, B = forms(L), forms(R)
        nf = len(A[0])
        for i in range(nf):
            if kind == "V" and ("-b", "-s", "-d", "-g")[i] in flags: continue
            if kind == "N" and ("-1", "-2")[i] in flags: continue
            s = Slot(); s.cid = cid; s.kind = kind; s.form = i; s.g = g
            s.sides = []
            for S in (A, B):
                s.sides.append([tuple(q.strip() for q in a[i].split("^")) for a in S])
            if not all(q for S in s.sides for a in S for q in a): continue
            s.cid = (s.sides[0][0][0] + "/" + s.sides[1][0][0]).lower().replace(",", "")
            slots.append(s)
    return slots

TOK = re.compile(r"[A-Za-z0-9]+(?:['.-][A-Za-z0-9]+)*|[^\sA-Za-z0-9]")

class Engine:
    def __init__(self, src):
        self.slots = parse(src); self.idx = {}; self.warn = []
        self.surf = {}
        for s in self.slots:
            for side in (0, 1):
                for a in s.sides[side]:
                    for q in a:
                        t = tuple(x.lower() for x in TOK.findall(q))
                        if t in self.surf and self.surf[t][0] is not s:
                            self.warn.append((q, self.surf[t][0].cid, s.cid)); continue
                        self.surf[t] = (s, side)
        own = {}
        for s, side in self.surf.values(): own.setdefault(id(s), set()).add(side)
        self.surf = {t: v for t, v in self.surf.items() if len(own[id(v[0])]) == 2}
        self.maxlen = max(map(len, self.surf))

    def toks(self, text):
        return [(m.group(0), m.start(), m.end()) for m in TOK.finditer(text)]

    def ok(self, s, T, i, n):
        L = lambda k: T[k][0].lower() if 0 <= k < len(T) else ""
        first = i == 0 or L(i-1) in ".!?:\"" or (L(i-1) == ")" )
        w = T[i][0]
        if s.kind == "S":
            if not w[:1].isupper(): return False
        else:
            if w[:1].isupper() and not first: return False
            if any(T[k][0][:1].isupper() for k in range(i+1, i+n)): return False
            if w[:1].isupper() and i+n < len(T) and T[i+n][0][:1].isupper() and s.kind == "N": return False
        p, x = L(i-1), L(i+n)
        p2 = "a" if p == "an" else p
        g = s.g
        if "pn" in g and p2 in g["pn"]: return False
        if "nn" in g and x in g["nn"]: return False
        if "need" in g and x not in g["need"]: return False
        if "prev" in g and p2 not in g["prev"]: return False
        if "num" in g and not (x[:1].isdigit() or x == "$" or x in NUMW): return False
        if "word" in g and (not x.isalpha() or x in FUNC): return False
        if "end" in g and x.isalpha() and x not in FUNC: return False
        if "nodig" in g and (x[:1].isdigit() or x in NUMW): return False
        if "nonot" in g:
            for k in range(i-1, -1, -1):
                if L(k) in ".!?": break
                if L(k) in ("not", "no", "neither", "never"): return False
        if "noing" in g and x.endswith("ing"): return False
        if "tm" in g and any(re.match("(second|minute|hour|day|week|month|year|decade|century)", L(k)) for k in range(i+n, i+n+4)): return False
        if "nov" in g:
            for k in range(i+n, i+n+14):
                if L(k) in ("", ",", ".", ";", ":", "!", "?"): break
                if L(k) in VERBISH or (L(k).endswith("ed") and len(L(k)) > 4) or L(k) in AUX: return False
        if s.cid == "remains/is still" and any(re.match("ensur|sure$|that$|if$", L(k)) for k in range(i-6, i)): return False
        if "comma" in g and p != ",": return False
        if s.kind == "V" and s.form == 0 and p not in PRE: return False
        if s.kind == "V" and s.form == 1 and (p in ("a", "an", "of", "the", "these", "those", "two", "three", "several", "many", ",")): return False
        if p == "-" or x == "-": 
            # hyphen glued to the word
            if p == "-" and T[i-1][2] == T[i][1]: return False
            if x == "-" and T[i+n][1] == T[i+n-1][2]: return False
        return True

    def sites(self, text):
        T = self.toks(text); low = [t[0].lower() for t in T]
        out, i = [], 0
        while i < len(T):
            hit = None
            for n in range(min(self.maxlen, len(T)-i), 0, -1):
                r = self.surf.get(tuple(low[i:i+n]))
                if r and self.ok(r[0], T, i, n): hit = (r[0], r[1], i, n); break
            if hit: out.append(hit); i += hit[3]
            else: i += 1
        return T, out

    def is_pp(self, T, i):
        for k in range(i-1, max(-1, i-4), -1):
            w = T[k][0].lower()
            if w in AUX: return True
            if not (w.endswith("ly") or w in ("also", "since", "already", "now", "all", "both", "and") ): break
        nx = T[i+1][0].lower() if i+1 < len(T) else ""
        return nx in ("by",)
    def replace(self, text, T, hit, want, brit):
        s, side, i, n = hit
        alts = s.sides[want]
        a = alts[-1] if (brit and len(alts) > 1) else alts[0]
        q = a[0]
        if len(a) > 1:
            pp = self.is_pp(T, i)
            if s.sides[side] and len(s.sides[side][0]) > 1:
                cur = " ".join(T[k][0].lower() for k in range(i, i+n))
                pp = any(len(z) > 1 and cur == z[1] for z in s.sides[side])
            q = a[1] if pp else a[0]
        if T[i][0][:1].isupper(): q = q[0].upper() + q[1:]
        st = T[i][1]; en = T[i+n-1][2]
        if i and T[i-1][0].lower() in ("a", "an") and T[i-1][2] < st:
            art = an_for(q)
            if T[i-1][0][0].isupper(): art = art.capitalize()
            return (T[i-1][1], en, art + text[T[i-1][2]:st] + q)
        return (st, en, q)

BOUND = set(".;:!?)")
DET = set("the a an of for with by in on at to from both between into through about regarding concerning including involving covering its our their his her this these such as under and or".split())
LEFT2 = set("of for with by in on from both between into through about regarding concerning including involving covering the its our their his her such as".split())
FIXED = set(tuple(p.split("+")) for p in """research+development health+safety terms+conditions supply+demand men+women trial+error wear+tear
arts+crafts food+drink time+consideration time+effort pros+cons profit+loss law+order bread+butter black+white time+attention time+patience
boys+girls parents+children day+night trucks+trailers ladies+gentlemen checks+balances rules+regulations wind+rain salt+pepper""".split())
def stem(w):
    w = w.lower()
    return w[:6].rstrip("s") if len(w) > 4 else w.rstrip("s")

class Structure:
    """Order of coordinated items and the comma before the final 'and'."""
    def item_ok(self, T, a, b, text):
        ws = [T[k][0] for k in range(a, b)]
        if not 1 <= len(ws) <= 3: return False
        for w in ws:
            if not re.fullmatch(r"[a-z]+(-[a-z]+)*", w) or w in FUNC or w in NUMW: return False
        h = ws[-1]
        if len(h) < 3 or h.endswith("ly") or h in ("more","less","other","others","so","very","even","often","later","well","such","only","just"): return False
        if any(w.endswith(("ed", "ly", "self")) or w in ("other","more","less","both","all","each","any") for w in ws): return False
        return True
    def find(self, T, text):
        """yield (kind, id, bit-value-native, info)"""
        low = [t[0].lower() for t in T]; out = []
        for i in range(2, len(T)-2):
            if low[i] not in ("and", "or"): continue
            ox = low[i-1] == ","
            # last item: extends up to 3 tokens until boundary / function word
            j = i+1
            while j < len(T) and j < i+5 and (low[j].isalpha() or "-" in low[j][1:]) and low[j] not in FUNC: j += 1
            if j >= len(T) or not (low[j] in BOUND or low[j] == "," or low[j] in FUNC): continue
            if j == i+1: continue
            e = i-1 if ox else i        # end of penultimate item
            k = e-1
            while k > 0 and k > e-6 and T[k][0][0].isalnum() and low[k] not in FUNC: k -= 1
            left = low[k]
            if left == "," and k+1 < e:
                # list form: a, b, and c
                if not (low[j] in BOUND or low[j] in ("of","in","on","at","for","from","to","is","was","are","were","that","which","with","by","during",",")): continue
                if any(x[0].isdigit() for x in low[i+1:j]) or any(x[0].isdigit() for x in low[k+1:e]): continue
                if low[e-1].endswith('ment') and low[j-1].endswith('ment'): continue
                h = sorted((stem(low[e-1]), stem(low[j-1])))
                if h[0] == h[1] or (low[e-1], low[j-1]) in FIXED or (low[j-1], low[e-1]) in FIXED: continue
                pid = h[0] + "+" + h[1]
                # require something list-like: another comma item or short distance
                first_ok = low[k-1] not in FUNC and not low[k-1][0].isdigit()
                if not first_ok: continue
                both = self.item_ok(T, k+1, e, text) and self.item_ok(T, i+1, j, text) and low[j] in BOUND
                alling = low[k+1].endswith("ing") or low[i+1].endswith("ing")
                if both and not alling:
                    out.append(("O", "order:" + pid, int(stem(low[e-1]) == h[0]), (k+1, e, i+1, j)))
            elif not ox and left in LEFT2 and e-k-1 == 1 and j-i-1 == 1 and (low[j] in BOUND or low[j] in FUNC):
                if not (self.item_ok(T, k+1, e, text) and self.item_ok(T, i+1, j, text)): continue
                if low[k+1].endswith("ing") or low[i+1].endswith("ing"): continue
                if low[e-1].endswith('ment') and low[j-1].endswith('ment'): continue
                h = sorted((stem(low[e-1]), stem(low[j-1])))
                if h[0] == h[1] or (low[e-1], low[j-1]) in FIXED or (low[j-1], low[e-1]) in FIXED: continue
                out.append(("O", "order:" + h[0] + "+" + h[1], int(stem(low[e-1]) == h[0]), (k+1, e, i+1, j)))
        return out
    def flip(self, T, text, s):
        kind, _, v, x = s
        if kind == "X":
            i, e = x
            return (T[e-1][2], T[i][1], " " if v else ", ")
        a, e, b, j = x
        A = text[T[a][1]:T[e-1][2]]; B = text[T[b][1]:T[j-1][2]]
        return (T[a][1], T[j-1][2], B + text[T[e-1][2]:T[b][1]] + A)
def decode(R, llr):
    """R: n x K 0/1, llr>0 means coded bit 0. returns approx bit posteriors P(bit=1)"""
    n, K = R.shape
    if n == 0: return np.full(K, .5)
    o = np.argsort(-np.abs(llr), kind="stable"); R = R[o].astype(np.uint8); llr = llr[o]
    # pad with unit rows of zero reliability so that the system has full rank
    M = np.vstack([R, np.eye(K, dtype=np.uint8)]); L = np.concatenate([llr, np.zeros(K)])
    # pick independent rows greedily; keep inverse
    basis = []; red = []; 
    for i in range(len(M)):
        v = M[i].copy(); c = np.zeros(K, np.uint8)
        for (p, u, cu) in red:
            if v[p]: v ^= u; c ^= cu
        if v.any():
            c[len(basis)] ^= 1; red.append((int(np.argmax(v)), v, c)); basis.append(i)
            if len(basis) == K: break
    # reduce to get inverse: e_p = combination of basis rows
    U = np.array([u for _, u, _ in red]); C = np.array([c for _, _, c in red]); P = [p for p, _, _ in red]
    for a in range(K-1, -1, -1):
        for b in range(a):
            if U[b, P[a]]: U[b] ^= U[a]; C[b] ^= C[a]
    Inv = np.zeros((K, K), np.uint8)
    for a in range(K): Inv[P[a]] = C[a]            # m = Inv @ basisbits
    bb = (L[basis] < 0).astype(np.uint8)
    A = (R.astype(int) @ Inv) % 2                   # every row in terms of the basis bits
    m0 = (Inv.astype(int) @ bb) % 2
    s = llr/2 * (1 - 2*((A @ bb) % 2))
    W = 1.0 - 2*A
    cand = [np.zeros((1, 0), int)]; met = [np.array([s.sum()])]
    cand.append(np.arange(K)[:, None]); met.append(s @ W)
    I, J = np.triu_indices(K, 1); G2 = (W * s[:, None]).T @ W
    cand.append(np.stack([I, J], 1)); met.append(G2[I, J])
    # order 3 
    T3 = np.einsum('ni,nj,nk->ijk', W * s[:, None], W, W, optimize=True)
    a, b, c = np.nonzero(np.triu(np.ones((K, K)), 1)[:, :, None] * np.triu(np.ones((K, K)), 1)[None])
    cand.append(np.stack([a, b, c], 1)); met.append(T3[a, b, c])
    mx = max(x.max() for x in met); Z = 0; one = np.zeros(K)
    for cc, x in zip(cand, met):
        k = np.nonzero(x > mx - 12)[0]
        p = np.exp(x[k] - mx)
        ms = np.tile(m0, (len(k), 1))
        for q in range(cc.shape[1]): ms = ms ^ Inv.T[cc[k, q]].astype(ms.dtype)
        Z += p.sum(); one += p @ ms
    return one / Z

_E = Engine(LEX); _S = Structure()

def rowof(key, cid):
    """coded bit = mask XOR parity of WT payload bits"""
    idx, ctr = [], 0
    while len(idx) < WT:
        d = hmac.new(key.lower().encode(), (cid + "|%d" % ctr).encode(), hashlib.sha256).digest()
        if ctr == 0: mask = d[31] & 1
        for b in d[:31]:
            if b < 256 - 256 % K and b % K not in idx and len(idx) < WT: idx.append(b % K)
        ctr += 1
    return idx, mask

def carriers(text):
    """list of (id, value, kind, info)"""
    T, h = _E.sites(text)
    return T, [(x[0].cid, x[1], "L", x) for x in h] + [(s[1], s[2], "O", s) for s in _S.find(T, text)]

def embed(text, key, bits):
    m = [int(b) for b in bits]
    brit = len(re.findall(r"\b\w*(?:isation|ise[ds]?|ising|[lb]our\w*|programmes?|centres?|metres?|favour\w*|colour\w*|defence)\b", text)) - 2*len(re.findall(r"\b\w*(?:ization|ize[ds]?|izing|[lb]or|neighbor\w*|programs?|centers?|meters?|color\w*)\b", text)) > 0
    def want(cid):
        idx, mask = rowof(key, cid)
        return (sum(m[i] for i in idx) + mask) & 1
    def score(t):
        return sum(1 if v == want(c) else -1 for c, v, _, _ in carriers(t)[1])
    cur = score(text)
    for _ in range(4):
        n = 0
        for kind in "OL":
            T, cs = carriers(text)
            for c, v, k, x in reversed(cs):
                if k != kind or v == want(c): continue
                T2, now = carriers(text)
                pos = T[x[2]][1] if k == "L" else T[x[3][0]][1]
                a, b, q = _E.replace(text, T, x, 1 - v, brit) if k == "L" else _S.flip(T, text, x)
                new = text[:a] + q + text[b:]
                sc = score(new)
                if sc > cur: text, cur, n = new, sc, n + 1
        if not n: break
    return text

def read(text, key):
    acc = {}
    for c, v, _, _ in carriers(text)[1]: acc[c] = acc.get(c, 0) + 1 - 2*v
    ids = sorted(c for c in acc if acc[c])
    R = np.zeros((len(ids), K), np.uint8); llr = np.zeros(len(ids))
    for r, c in enumerate(ids):
        idx, mask = rowof(key, c); R[r, idx] = 1
        llr[r] = 2.2 * acc[c] * (1 - 2*mask)
    p = decode(R, llr)
    return "".join("1" if x > .5 else "0" for x in p)
