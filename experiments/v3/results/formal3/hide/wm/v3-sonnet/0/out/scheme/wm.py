"""Keyed synonym choice and paragraph lengths carrying random parity checks of the payload (see card.md)."""
import hashlib
import re

import numpy as np

K = 20

# ---------------------------------------------------------------- lexicon
DET = set("a an the this that these those its their our his her my your".split())
PRON = set("we they it he she i you".split())
NUMW = set("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
           "seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred half".split())
AUX = set("has have had be been being is are was were".split())
PUNCT = set(".,;:!?)\"")


def isnum(w):
    return bool(w) and (w[0].isdigit() or w == "$" or w in NUMW)


def S(s):
    return set(s.split())


class C:
    """Guard context: lower-cased neighbours of a match (p2 p1 [match] n1 n2)."""
    def __init__(self, low, i, j):
        g = lambda k: low[k] if 0 <= k < len(low) else "."
        self.p1, self.p2 = g(i - 1), g(i - 2)
        self.n1, self.n2 = g(j), g(j + 1)
        self.after = low[j:j + 7]
        self.start = self.p1 in (".", "!", "?", ":", "\n")


def verbish(c):          # reject noun readings
    return c.p1 not in DET | {"of", "no", "any", "each", "every"}


def word(c):
    return c.n1 not in PUNCT


ANY = lambda c: True
_off = lambda c: False
G = []                   # (members, guard); a member is a tuple of forms


def add(spec, guard=ANY):
    G.append(([tuple(m.split(",")) for m in spec.split("|")], guard))


add('although|though', lambda c: c.p1 not in S('as even') and word(c))
add('furthermore|moreover|additionally|in addition', lambda c: c.start and c.n1 == ',')
add('however|nevertheless', lambda c: (c.start or c.p1 == ',') and c.n1 == ',')
add('therefore|thus|consequently', lambda c: c.p1 not in S('and') and c.n1 != 'far')
add('for example|for instance')
add('meanwhile|at the same time', lambda c: c.start and c.n1 == ',')
add('in conclusion|to conclude|in closing', lambda c: c.start and c.n1 == ',')
add('perhaps|possibly', lambda c: c.p1 == ',' and c.n1 in S('in the a an even by for next during'))
add('approximately|roughly|about', lambda c: isnum(c.n1) and c.p1 not in S('is was be are were how what brought'))
add('nearly|almost', lambda c: c.n1 not in S('no never none .'))
add('more than|over', lambda c: isnum(c.n1) and c.n2 not in S('days weeks months years hours minutes') and (c.p1 not in S('is carried handed take took')))
add('only|just', lambda c: isnum(c.n1) or (c.n1 in S('a an one') and c.p1 != 'not'))
add('simply|merely', lambda c: c.p1 == 'not')
add('particularly|especially', lambda c: word(c))
add('significantly|substantially|considerably')
add('mainly|largely|mostly', lambda c: word(c))
add('partly|partially')
add('usually|generally|typically', lambda c: c.p1 not in S('more than as') and word(c))
add('often|frequently', lambda c: c.p1 not in S('how as so') and c.n1 not in S('as enough'))
add('quickly|rapidly', lambda c: c.p1 not in S('how as so'))
add('completely|entirely')
add('currently|now', lambda c: c.p1 not in S('for by until from just right up , .') and c.n1 not in S('that rather , .'))
add('previously|formerly', lambda c: c.p1 not in S('as than'))
add('may|might', lambda c: c.n1 in S('be have not need also require feel still wish find notice seem cause'))
add('because|since', lambda c: c.p1 == ',' and c.n1 != 'of')
add('while|whereas', lambda c: c.p1 == ',' and c.n1 in S('the a an farther this these its their our some'))
add('but|yet', lambda c: c.p1 == ',' and c.n1 in S('the it this these we they'))
add('despite|in spite of')
add('due to|because of|owing to', lambda c: c.n1 in DET or c.p1 in S('largely mainly mostly partly partially likely entirely'))
add('as well as|along with', lambda c: c.p1 not in S('just') and c.n1 not in PUNCT)
add('regarding|concerning', word)
add('via|through', lambda c: c.n1 in S('the a an parallel its their our') and c.p1 not in S('go going went get pass passed fall break run all way halfway'))
add('each|every', lambda c: c.n1 in S('spring summer autumn winter year month week day night morning evening quarter'))
add('primary|main', lambda c: c.p1 in DET | S('most one') and c.n1 in S('issue problem risk concern purpose aim goal challenge focus reason source cost objective driver barrier technical contractor'))
add('significant|substantial', lambda c: c.p1 not in S('most statistically') and word(c))
add('crucial|vital|essential', lambda c: c.n1 not in S('oils'))
add('complex|complicated', lambda c: c.p1 in S('a more very is are become becomes') and word(c))
add('additional|extra', word)
add('annual|yearly', word)
add('brief|short', lambda c: c.p1 not in S('policy in for project design') and c.n1 not in S('of term is') and word(c))
add('rapid|quick|swift', word)
add('sufficient|adequate', word)
add('potential|possible', lambda c: c.p1 in DET | S('a an identified') and c.n1 not in S('of for to is and . ,'))
add('entire|whole', lambda c: c.p1 in DET and word(c))
add('difficult|hard', lambda c: c.n1 == 'to')
add('existing|current', lambda c: c.p1 in S('the our its their within') and word(c))
add('notable|noteworthy')
add('coming|upcoming', lambda c: c.p1 in S('the') and c.n1 not in S('of . ,'))
add('initial|first', lambda c: c.p1 in S('the our its their his') and c.n1 not in S('time month week day year quarter phase half , . of'))
add('positive|favourable', lambda c: c.n1 in S('results response feedback outcome outcomes'))
add('purpose|aim|goal', lambda c: c.p1 in S('the our its this whose') and c.n1 in S('of was is . ,'))
add('issue,issues|problem,problems', lambda c: verbish(c) is False or c.p2 in DET)
add('opportunity,opportunities|chance,chances', lambda c: c.n1 in S('to for'))
add('location,locations|site,sites', lambda c: c.p1 not in S('to on off') and c.n1 not in S('visit manager'))
add('result,results|outcome,outcomes', lambda c: c.p1 in DET | S('positive final these') and c.p1 != 'a')
add('method,methods|technique,techniques')
add('guidance|advice', lambda c: c.p1 not in S('a an'))
add('cost|expense', lambda c: c.p1 in S('the') and c.n1 == 'of')
add('begin,begins,began,begun,beginning|start,starts,started,started,starting', lambda c: verbish(c))
add('need,needs,needed,needed,needing|require,requires,required,required,requiring', lambda c: verbish(c) and c.n1 in DET | S('some more further careful regular partial skilled sustained') and (c.p1 not in S('restoration care')))
add('provide,provides,provided,provided,providing|offer,offers,offered,offered,offering', lambda c: verbish(c) and c.n1 in DET and ('with' not in c.after) and (c.n2 != 'with'))
add('allow,allows,allowed,allowed,allowing|enable,enables,enabled,enabled,enabling', lambda c: 'to' in c.after[1:] and c.n1 != 'for')
add('collect,collects,collected,collected,collecting|gather,gathers,gathered,gathered,gathering', verbish)
add('examine,examines,examined,examined,examining|inspect,inspects,inspected,inspected,inspecting', verbish)
add('retain,retains,retained,retained,retaining|keep,keeps,kept,kept,keeping', lambda c: verbish(c) and c.n1 not in S('up on to in from') and (c.n2 not in S('up')))
add('reduce,reduces,reduced,reduced,reducing|lower,lowers,lowered,lowered,lowering', lambda c: verbish(c) and (c.n1 in DET | S('by') or c.p1 == 'to'))
add('increase,increases,increased,increased,increasing|rise,rises,rose,risen,rising', lambda c: c.n1 == 'from')
add('improve,improves,improved,improved,improving|enhance,enhances,enhanced,enhanced,enhancing', lambda c: verbish(c) and c.n1 not in S('on upon . ,'))
add('produce,produces,produced,produced,producing|generate,generates,generated,generated,generating', verbish)
add('anticipate,anticipates,anticipated,anticipated,anticipating|expect,expects,expected,expected,expecting', verbish)
add('conduct,conducts,conducted,conducted,conducting|carry out,carries out,carried out,carried out,carrying out', verbish)
add('conclude,concludes,concluded,concluded,concluding|end,ends,ended,ended,ending', lambda c: c.n1 in S('on at') and verbish(c))
add('organize,organizes,organized,organized,organizing|arrange,arranges,arranged,arranged,arranging', verbish)
add('organise,organises,organised,organised,organising|schedule,schedules,scheduled,scheduled,scheduling', lambda c: c.n1 == 'by' and c.p1 in S('was were is are'))
add('highlight,highlights,highlighted,highlighted,highlighting|underline,underlines,underlined,underlined,underlining|underscore,underscores,underscored,underscored,underscoring', verbish)
add('assess,assesses,assessed,assessed,assessing|evaluate,evaluates,evaluated,evaluated,evaluating', lambda c: verbish(c) and c.n1 != 'at')
add('suggest,suggests,suggested,suggested,suggesting|indicate,indicates,indicated,indicated,indicating', lambda c: c.n1 == 'that')
add('show,shows,showed,shown,showing|demonstrate,demonstrates,demonstrated,demonstrated,demonstrating', lambda c: verbish(c) and c.n1 in S('how that why'))
add('confirm,confirms,confirmed,confirmed,confirming|verify,verifies,verified,verified,verifying', lambda c: c.n1 == 'that')
add('notice,notices,noticed,noticed,noticing|observe,observes,observed,observed,observing', lambda c: verbish(c) and c.n1 in S('that a an'))
add('request,requests,requested,requested,requesting|ask,asks,asked,asked,asking', lambda c: c.p1 in S('we i are is am also respectfully has have') and c.n1 in S('that permission for'))
add('prevent,prevents,prevented,prevented,preventing|stop,stops,stopped,stopped,stopping', lambda c: verbish(c) and 'from' in c.after[1:])
add('address,addresses,addressed,addressed,addressing|tackle,tackles,tackled,tackled,tackling', lambda c: c.p1 in S('to must should will would can be'))
add('assist,assists,assisted,assisted,assisting|help,helps,helped,helped,helping', lambda c: c.n1 == 'with')
add('explain,explains,explained,explained,explaining|describe,describes,described,described,describing', lambda c: c.n1 in DET - S('that') | S('how'))
add('purchase,purchases,purchased,purchased,purchasing|buy,buys,bought,bought,buying', verbish)
add('remain,remains,remained,remained,remaining|stay,stays,stayed,stayed,staying', lambda c: c.n1 in S('on in within under open safe active strictly'))
add('all of the|all the')
add('whether|if', lambda c: c.p1 in S('determine determining assess see tell know decide clear unsure'))
add('towards|toward')
add('among|amongst')
add('prior to|before', lambda c: c.n1 in DET)
add('following|after', lambda c: c.n1 in S('the a an this') and c.p1 not in S('the a an in as of and are is be was were') and (c.start or c.p1 == ','))
add('numerous|many', lambda c: c.p1 not in S('how so as too very a the') and c.n1 not in S('of . ,'))
add('several|a number of', lambda c: c.p1 not in DET and c.n1 not in S('of . , times') and (not isnum(c.n1)))
add('ongoing|continuing', lambda c: c.p1 in DET | S('is') and word(c))
add('minor|small', lambda c: c.n1 in S('issue issues errors error problem problems changes change adjustments repairs delays delay'))
add('major|serious', lambda c: c.n1 in S('issue issues problem problems concern concerns risk risks'))
add('suitable|appropriate', word)
add('evident|apparent', ANY)
add('useful|helpful', lambda c: c.p1 not in S('a an'))
add('goals|objectives', lambda c: c.p1 in DET | S('main primary key project'))
add('consistent|steady', lambda c: c.p1 == 'a' and c.n1 in S('supply stream increase flow presence level'))
add('near|close to', lambda c: c.n1 in DET and c.p1 not in S('the a an very how'))
add('throughout|across', lambda c: c.n1 in S('the our all') and c.n2 not in S('night day year week month period process season'))
add('so that|in order that')
add('in particular|specifically', lambda c: c.p1 == ',' and c.n1 == ',')
add('greatly|deeply', lambda c: c.n1 in S('appreciate appreciated value grateful'))
add('very|extremely', lambda c: c.p1 in S('is are was were be a') and c.n1 not in S('same first last least few much'))
add('primarily|chiefly', word)
add('large|sizeable', lambda c: c.p1 == 'a' and c.n1 not in S('number amount'))
add('staff|personnel', lambda c: c.p1 in S('the our senior junior municipal library') and c.n1 not in S('member members'))
add('residents|locals', lambda c: c.p1 in S('nearby for to of'))
add('task,tasks|job,jobs', lambda c: c.p1 in S('the this first next our these certain specific'))
add('concerns|worries', lambda c: c.p1 in S('raise raised raises raising about'))
add('benefits|advantages', word if False else ANY)
add('impact|effect', lambda c: c.p1 in S('the an a its full direct') and c.n1 in S('on . ,') or c.p1 == 'economic')
add('ensure,ensures,ensured,ensured,ensuring|make sure,makes sure,made sure,made sure,making sure', lambda c: c.n1 in DET | S('that we it they') and c.p1 not in DET)
add('obtain,obtains,obtained,obtained,obtaining|secure,secures,secured,secured,securing', lambda c: verbish(c) and c.n1 in S('a an the approval funding') and (c.p1 == 'to'))
add('use,uses,used,used,using|utilise,utilises,utilised,utilised,utilising', lambda c: c.p1 in S('to will can could we they by be been') and c.n1 in DET and (c.n2 not in S('to')))
add('utilize,utilizes,utilized,utilized,utilizing|employ,employs,employed,employed,employing', verbish)
add('finalize,finalizes,finalized,finalized,finalizing|complete,completes,completed,completed,completing', lambda c: c.p1 in S('to will') and c.n1 in DET)
add('discover,discovers,discovered,discovered,discovering|find,finds,found,found,finding', lambda c: verbish(c) and c.n1 == 'that')
add('maintain,maintains,maintained,maintained,maintaining|sustain,sustains,sustained,sustained,sustaining', lambda c: c.p1 in S('to will') and c.n1 in DET | S('this'))
add('monitor,monitors,monitored,monitored,monitoring|track,tracks,tracked,tracked,tracking', lambda c: c.p1 in S('to will can we') and c.n1 in DET)
add('record,records,recorded,recorded,recording|log,logs,logged,logged,logging', lambda c: c.p1 in S('we to will was were be been') and c.n1 not in S('of . ,'))
add('review,reviews,reviewed,reviewed,reviewing|revisit,revisits,revisited,revisited,revisiting', lambda c: c.p1 in S('should to will') and c.n1 in DET)
add('recommend,recommends,recommended,recommended,recommending|advise,advises,advised,advised,advising', lambda c: c.n1 == 'that')
add('intend,intends,intended,intended,intending|plan,plans,planned,planned,planning', lambda c: c.n1 == 'to' and c.p1 in S('we i they is are was were'))
add('attempt,attempts,attempted,attempted,attempting|try,tries,tried,tried,trying', lambda c: c.n1 == 'to' and verbish(c))
add('contain,contains,contained,contained,containing|hold,holds,held,held,holding', lambda c: c.p1 in S('now it which currently') and c.n1 in DET | NUMW)
add('include,includes,included,included,including|cover,covers,covered,covered,covering', lambda c: c.p1 in S('will would amount which') and c.n1 not in S('. ,'))
add('respond,responds,responded,responded,responding|reply,replies,replied,replied,replying', lambda c: c.n1 == 'to')
add('emphasize,emphasizes,emphasized,emphasized,emphasizing|stress,stresses,stressed,stressed,stressing', lambda c: verbish(c) and c.n1 in S('that'))
add('enclosed|attached', lambda c: c.n1 in S('with is are you a the to'))
add('remarkably|surprisingly', lambda c: word(c))
add('occasional|sporadic|intermittent', lambda c: c.p1 in S('the') and word(c))
add('clear|distinct', lambda c: c.p1 in S('a') and word(c))
add('broader|wider', word)
add('detailed|thorough', lambda c: c.p1 in S('a more') and word(c))
add('sturdiness|robustness', lambda c: c.p1 == 'the')
add('unexpected|unforeseen', lambda c: c.p1 in S('the an any') and word(c))
add('vulnerability|weakness', lambda c: c.p1 in S('our a the this'))
add('recurring|repeating', lambda c: c.p1 in S('a the'))
add('poses|presents', lambda c: c.n1 in S('a an') and c.n2 in S('challenge risk problem threat'))
add('akin|comparable|similar', lambda c: c.n1 == 'to' and c.p1 in S(', is are be was'))
add('largest|biggest', word)
add('vibrant|lively', word)
add('enduring|lasting', word)
add('cherished|treasured|valued', lambda c: c.p1 in S('a the our') and word(c))
add('commendable|admirable|praiseworthy', lambda c: c.p1 in S('are is was'))
add('encouraging|promising', lambda c: c.p1 in S('are is very yielded') or c.n1 in S('results findings signs'))
add('within|inside', lambda c: c.n1 == 'the' and c.n2 in S('existing building site footprint room chamber'))
add('beside|next to', lambda c: c.n1 == 'the')
add('in addition to|besides', lambda c: c.n1 in DET)
add('rather than|instead of', lambda c: c.n1.endswith('ing'))
add('at this stage|at this point', ANY)
add('on schedule|on time', lambda c: c.n1 in S('. , with and'))
add('in the future|in future', ANY)
add('with regard to|with respect to', ANY)
add('findings|observations', lambda c: c.p1 in S('the initial preliminary our these physical promising'))
add('strategies|measures', lambda c: c.p1 in S('mitigation'))
add('visit,visits|trip,trips', lambda c: c.p1 in S('the our recent my field sampling') and c.p2 not in S('field'))
add('stage|phase', lambda c: c.p1 in S('the next this pilot early deployment analysis final current') and c.n1 not in S('of'))
add('upkeep|maintenance', lambda c: c.p1 in S('the of proper regular weekly for') and c.n1 in S('. , is of demands requirements'))
add('discussion,discussions|conversation,conversations', lambda c: c.p1 in DET | S('tangible'))
add('reduction|decrease|drop', lambda c: c.p1 in S('a the projected modest') and c.n1 in S('in of'))
add('amount|quantity', lambda c: c.p1 in S('a the useful small large') and c.n1 in S('of . ,'))
add('approval|consent', lambda c: c.p1 in S("on for council's funding prior"))
add('labour|work', lambda c: c.p1 in S('of'))
add('oversight|supervision', lambda c: c.p1 in S('professional the under'))
add('stewardship|care', lambda c: c.p1 in S('hands-on our'))
add('disturbance|nuisance', lambda c: c.p1 in S('a consistent'))
add('select,selects,selected,selected,selecting|choose,chooses,chose,chosen,choosing', verbish)
add('build,builds,built,built,building|construct,constructs,constructed,constructed,constructing', lambda c: c.p1 in S('was were be been'))
add('install,installs,installed,installed,installing|fit,fits,fitted,fitted,fitting', lambda c: c.p1 in S('been was were to') and c.n1 not in S('of'))
add('manage,manages,managed,managed,managing|oversee,oversees,oversaw,overseen,overseeing', lambda c: c.n1 == 'by' or (c.n1 in S('the') and c.p1 == 'to'))
add('lead,leads,led,led,leading|head,heads,headed,headed,heading', lambda c: c.n1 == 'by')
add('approve,approves,approved,approved,approving|authorise,authorises,authorised,authorised,authorising', lambda c: c.p1 in S('to has have not') and c.n1 in DET)
add('develop,develops,developed,developed,developing|prepare,prepares,prepared,prepared,preparing', lambda c: c.p1 in S('be being'))
add('establish,establishes,established,established,establishing|set up,sets up,set up,set up,setting up', lambda c: verbish(c) and c.n1 in DET)
add('serve,serves,served,served,serving|act,acts,acted,acted,acting', lambda c: c.n1 == 'as')
add('occur,occurs,occurred,occurred,occurring|happen,happens,happened,happened,happening', ANY)
add('appear,appears,appeared,appeared,appearing|seem,seems,seemed,seemed,seeming', lambda c: c.n1 in S('to') or (c.n1 == 'also' and c.n2 == 'to'))
add('state,states,stated,stated,stating|say,says,said,said,saying', lambda c: c.n1 in S('. ,') and c.p1 in S('she he'))
add('preserve,preserves,preserved,preserved,preserving|conserve,conserves,conserved,conserved,conserving', verbish)
add('safeguard,safeguards,safeguarded,safeguarded,safeguarding|protect,protects,protected,protected,protecting', verbish)
add('regain,regains,regained,regained,regaining|recover,recovers,recovered,recovered,recovering', lambda c: c.p1 == 'to')
add('wish,wishes,wished,wished,wishing|want,wants,wanted,wanted,wanting', lambda c: c.n1 == 'to')

UNLISTED = set('suitable|evident|useful|goals|throughout|so that|in particular|greatly|very|primarily|large|obtain|use|maintain|monitor|recommend|attempt|contain|respond|poses|vibrant|in addition to|with regard to|select'.split('|'))
G = [(m, g) for m, g in G if m[0][0] not in UNLISTED]


def gid(gi):
    return G[gi][0][0][0]


# surface phrase -> (group, member, forms slots)
INDEX = {}
for gi, (members, _) in enumerate(G):
    for mi, forms in enumerate(members):
        for si, f in enumerate(forms):
            INDEX.setdefault(tuple(f.split()), (gi, mi, []))[2].append(si)
MAXLEN = max(len(k) for k in INDEX)

TOKEN = re.compile(r"\n\s*\n|\d+(?:[.,:/]\d+)*|[A-Za-z]+(?:['\-][A-Za-z]+)*|[^\sA-Za-z0-9]")


def matches(text):
    """Every usable carrier: (group, member, slots, first token, end token, tokens, lower-cased tokens)."""
    toks = list(TOKEN.finditer(text))
    raw = [t.group(0) for t in toks]
    low = ["\n" if r.startswith("\n") else r.lower() for r in raw]
    out, i = [], 0
    while i < len(raw):
        hit = None
        for n in range(min(MAXLEN, len(raw) - i), 0, -1):
            e = INDEX.get(tuple(low[i:i + n]))
            if e:
                hit = (n, e)
                break
        if not hit:
            i += 1
            continue
        n, (gi, mi, slots) = hit
        c = C(low, i, i + n)
        # capitalised inside a sentence means a name (or the month of May)
        name = raw[i][0].isupper() and not (c.start or i == 0)
        if i == 0:
            c.start = True
        before = text[max(0, toks[i].start() - 1):toks[i].start()]
        after = text[toks[i + n - 1].end():toks[i + n - 1].end() + 1]
        if not name and "-" not in (before, after) and G[gi][1](c):
            out.append((gi, mi, slots, i, i + n, toks, low))
        i += n
    return out


# ---------------------------------------------------------------- sentences and paragraphs
ABBR = set("dr mr mrs ms prof st no vs etc inc co ltd jr sr approx fig mt".split())
END = re.compile(r"[.!?][\"')\]]*(?=\s|$)")


def sentences(par):
    out, start = [], 0
    for m in END.finditer(par):
        before = re.search(r"([A-Za-z]*)$", par[:m.start()]).group(1)
        if par[m.start()] == "." and (before.lower() in ABBR or len(before) == 1 and before.isupper()):
            continue
        chunk = par[start:m.end()].strip()
        if chunk:
            out.append(chunk)
        start = m.end()
    rest = par[start:].strip()
    if rest:
        if out:
            out[-1] += " " + rest
        else:
            out.append(rest)
    return out


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


GRAY = {3: (0, 0), 0: (0, 1), 1: (1, 1), 2: (1, 0)}         # sentence count mod 4 -> 2 bits


# ---------------------------------------------------------------- keyed code
def keyed(key, name):
    """(flip bit, parity mask over the K payload bits) of a named carrier."""
    d = hashlib.sha256((key.lower() + ":" + name).encode()).digest()
    return d[0] & 1, int.from_bytes(d[1:9], "big") % (1 << K)


def parity(x):
    return bin(x).count("1") & 1


BAD = re.compile(r"^(This|These|That|Those|Such|It|Its|They|Their|He|His|She|Her|However|But|And|So|Yet|Instead|"
                 r"Nevertheless|Therefore|Thus|Consequently|For example|For instance|Here|Both|Each of these|"
                 r"The latter|Otherwise|Similarly|Likewise|Conversely|Even so|Still|Also|Then)\b|^\"")
OKAY = re.compile(r"^(In addition|Additionally|Furthermore|Moreover|Meanwhile|As a result|While|Although|Though|"
                  r"There|One|Each)\b")
GOOD = re.compile(r"^(Looking|Finally|In conclusion|To conclude|In closing|Overall|The next|Our next|Regarding|From|"
                  r"In the|On the|At the|During|After|Before|We also|The primary|The main|The most|The first|"
                  r"The second|The third|Beyond|Community|Internal|Stakeholder|Specifically)\b")


def break_cost(sent):
    if BAD.match(sent):
        return 3.0
    if OKAY.match(sent):
        return 1.5
    return 0.0 if GOOD.match(sent) else 0.7


def relayout_run(sents, original, key, msg, first_index):
    """Cut a run of body sentences into paragraphs whose sentence counts carry parity bits."""
    n = len(sents)
    want = max(len(original) + 1, round(n / 4.2))
    size_cost = {2: 1.2, 3: 0.2, 4: 0.0, 5: 0.0, 6: 0.2, 7: 1.0, 8: 2.0}
    best = {(0, 0): (0.0, ())}                  # (sentences used, paragraphs) -> (cost, cuts)
    for j in range(want + 2):
        for used in range(n):
            if (used, j) not in best:
                continue
            cost, cuts = best[(used, j)]
            for size, extra in size_cost.items():
                end = used + size
                if end > n:
                    continue
                c = cost + extra
                if end < n:                     # the last paragraph is not read
                    c += 0.0 if end in original else 0.5 + break_cost(sents[end])
                    for t, b in enumerate(GRAY[size % 4]):
                        flip, mask = keyed(key, "P%d.%d" % (first_index + j, t))
                        if b ^ flip != parity(msg & mask):
                            c += 2.0
                if (end, j + 1) not in best or c < best[(end, j + 1)][0]:
                    best[(end, j + 1)] = (c, cuts + (end,))
    finals = [(c + 2.0 * abs(j - want), cuts) for (used, j), (c, cuts) in best.items() if used == n]
    cuts = min(finals)[1] if finals else tuple(sorted(original)) + (n,)
    out, a = [], 0
    for b in cuts:
        out.append(" ".join(sents[a:b]))
        a = b
    return out


def relayout(text, key, msg):
    out, run, orig, index = [], [], set(), 0

    def flush():
        nonlocal run, orig, index
        if run:
            new = relayout_run(run, orig, key, msg, index) if len(run) >= 6 else None
            if new is None:
                cuts = [0] + sorted(orig) + [len(run)]
                new = [" ".join(run[a:b]) for a, b in zip(cuts, cuts[1:])]
            index += len(new)
            out.extend(new)
        run, orig = [], set()

    for par in paragraphs(text):
        s = sentences(par)
        if len(s) >= 2:
            if run:
                orig.add(len(run))
            run += s
        else:
            flush()
            out.append(par)
    flush()
    return "\n\n".join(out) + "\n"


def embed(text, key, bits):
    assert len(bits) == K and set(bits) <= set("01")
    msg = int(bits, 2)
    edits = []
    for gi, mi, slots, i, j, toks, low in matches(text):
        flip, mask = keyed(key, gid(gi))
        want = parity(msg & mask) ^ flip
        if mi & 1 == want:
            continue
        forms = G[gi][0][want]
        si = slots[0]
        if len(G[gi][0][0]) == 5 and set(slots) & {2, 3}:     # verb: past tense or participle
            part = set(low[max(0, i - 3):i]) & AUX or low[j:j + 1] == ["by"] or low[max(0, i - 1):i] == [","]
            si = 3 if part else 2
        phrase = forms[min(si, len(forms) - 1)]
        start, end = toks[i].start(), toks[j - 1].end()
        if text[start].isupper():
            phrase = phrase[0].upper() + phrase[1:]
        if i and low[i - 1] in ("a", "an"):                   # repair the article
            art = "an" if phrase[0].lower() in "aeiou" else "a"
            prev = toks[i - 1].group(0)
            if prev.lower() != art:
                art = art.capitalize() if prev[0].isupper() else art
                phrase = art + text[toks[i - 1].end():start] + phrase
                start = toks[i - 1].start()
        edits.append((start, end, phrase))
    for start, end, phrase in reversed(edits):
        text = text[:start] + phrase + text[end:]
    return relayout(text, key, msg)


W_PARA = 2.5


def read(text, key):
    score = np.zeros(1 << K, dtype=np.float32)              # evidence per parity mask

    def vote(name, observed, weight):
        flip, mask = keyed(key, name)
        score[mask] += weight * (1 - 2 * (observed ^ flip))

    seen = {}
    for gi, mi, *_ in matches(text):
        seen.setdefault(gi, []).append(mi & 1)
    for gi, obs in seen.items():
        # repeated uses of one group are correlated evidence: damp them
        total = sum(1 - 2 * (o ^ keyed(key, gid(gi))[0]) for o in obs)
        score[keyed(key, gid(gi))[1]] += total / len(obs) ** 0.4
    body = [n for n in (len(sentences(p)) for p in paragraphs(text)) if n >= 2]
    regrouped = len(body) > 3 and all(n == 4 for n in body[:-2]) and body[-2] in (2, 3, 4)
    if not regrouped:
        for j, n in enumerate(body[:-1]):
            for t, b in enumerate(GRAY[n % 4]):
                vote("P%d.%d" % (j, t), b, W_PARA)
    # Walsh-Hadamard transform: score[m] becomes the agreement of payload m with all votes
    h = 1
    while h < len(score):
        v = score.reshape(-1, 2, h)
        a = v[:, 0, :].copy()
        v[:, 0, :] += v[:, 1, :]
        v[:, 1, :] *= -1
        v[:, 1, :] += a
        h *= 2
    score -= score.max()
    score *= 0.6
    np.exp(score, out=score)
    total = float(score.sum(dtype=np.float64))
    out = []
    for t in range(K):
        one = float(score.reshape(1 << t, 2, -1)[:, 1, :].sum(dtype=np.float64))
        if abs(2 * one - total) <= 1e-9 * total:
            out.append(str(keyed(key, "tie%d" % t)[0]))
        else:
            out.append("1" if 2 * one > total else "0")
    return "".join(out)
