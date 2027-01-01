"""Keyed synonym-choice watermark. See card.md."""
import math
import re, hashlib
import numpy as np

CONS = "bcdfghjklmnpqrstvwxyz"
IRR = {  # base: (past, participle)
 'begin':('began','begun'),'show':('showed','shown'),'rise':('rose','risen'),'fall':('fell','fallen'),'grow':('grew','grown'),
 'give':('gave','given'),'take':('took','taken'),'do':('did','done'),'see':('saw','seen'),'choose':('chose','chosen'),
 'draw':('drew','drawn'),'speak':('spoke','spoken'),'write':('wrote','written'),'undertake':('undertook','undertaken'),
 'go':('went','gone'),'come':('came','come'),'run':('ran','run'),'become':('became','become'),'get':('got','got'),
 'keep':('kept','kept'),'hold':('held','held'),'make':('made','made'),'find':('found','found'),'say':('said','said'),
 'tell':('told','told'),'think':('thought','thought'),'feel':('felt','felt'),'understand':('understood','understood'),
 'build':('built','built'),'lead':('led','led'),'leave':('left','left'),'meet':('met','met'),'spend':('spent','spent'),
 'put':('put','put'),'cut':('cut','cut'),'set':('set','set'),'split':('split','split'),'cost':('cost','cost'),'bring':('brought','brought'),
 'send':('sent','sent'),'stand':('stood','stood'),'win':('won','won'),'pay':('paid','paid'),'deal':('dealt','dealt'),
 'have':('had','had'),'be':('was','been'),'lay':('laid','laid'),'swap':('swapped','swapped'),'learn':('learned','learned'),
 'oversee':('oversaw','overseen'),'undergo':('underwent','undergone'),'overcome':('overcame','overcome'),'mean':('meant','meant'),'fit':('fitted','fitted'),'sit':('sat','sat'),'lie':('lay','lain'),
 'seek':('sought','sought'),'foresee':('foresaw','foreseen'),'reply':('replied','replied'),'bear':('bore','borne')}
DOUBLE = {'plan','drop','stop','submit','permit','occur','swap','fit','run','cut','put','set','get','split','begin','win','sit','log','refer','transfer','defer','control','commit','equip','spot','map'}
IRRN = {'person':'people','child':'children','criterion':'criteria','analysis':'analyses','emphasis':'emphases','basis':'bases',
        'spending':None,'equipment':None,'guidance':None,'advice':None,'help':None,'assistance':None,'support':None,'work':None,
        'knowledge':None,'understanding':None,'litter':None,'rubbish':None,'debris':None,'waste':None,'evidence':None,'funding':None,
        'money':None,'funds':None,'harm':None,'damage':None,'progress':None,'expertise':None,'feedback':None,'willingness':None,
        'readiness':None,'dedication':None,'cooperation':None,'collaboration':'collaborations','species':'species','premises':None,'signs':None,
        'comments':None,'responses':None,'indications':None,'series':'series','surroundings':None,'environment':'environments','people':None,
        'expenditure':None,'lack':None,'shortage':'shortages','enthusiasm':None,'interest':None,'attention':None,'stress':None,'litter':None,
        'mother or father':None,'direction':None,'counsel':None,'backing':None,'aid':None,'content':None,'teamwork':None,'authority':None}
BE = {'is','are','was','were','be','been','being'}
AUX = BE | {'have','has','had'}
PRON = {'we','they','he','she','i','it','which','that','who','you'}
MODAL = {'to','will','would','can','could','may','might','should','must','cannot','not','we','they','i','you','help','also','please','fully','better'}
DET = {'the','a','an','this','these','those','our','their','its','his','her','my','your','no','any','some','each','every','of','in','for','with','by','several','two','three','four','five','many','new','key','at','from','on'}

NOUNY = {'records','logs','documents','reports','plans','needs','requests','approaches','supports','measures','offers','limits','changes','results','moves','places','states','designs','estimates','answers','visits','reviews','links','shares','drops','falls','costs','functions','drafts','displays','repairs','increases','decreases','holds','talks','houses','separates'}

def ing(w):
    h, _, t = w.partition(' '); t = _ + t
    if h == 'be': return 'being' + t
    if h.endswith('ie'): return h[:-2] + 'ying' + t
    if h in DOUBLE: return h + h[-1] + 'ing' + t
    if h.endswith('e') and not h.endswith(('ee', 'oe', 'ye')): return h[:-1] + 'ing' + t
    return h + 'ing' + t
def es(h):
    if h == 'have': return 'has'
    if h == 'be': return 'is'
    if h[-1] == 'y' and h[-2] in CONS: return h[:-1] + 'ies'
    if h.endswith(('s', 'x', 'z', 'ch', 'sh')) or h in ('go', 'do'): return h + 'es'
    return h + 's'
def ed(h):
    if h in DOUBLE: return h + h[-1] + 'ed'
    if h.endswith('e'): return h + 'd'
    if h[-1] == 'y' and h[-2] in CONS: return h[:-1] + 'ied'
    return h + 'ed'
def verb(w):
    h, s, t = w.partition(' '); t = s + t
    p, q = IRR.get(h, (ed(h), ed(h)))
    return {'b': w, 's': es(h) + t, 'd': p + t, 'n': q + t, 'g': ing(w)}
def plural(w):
    if w in IRRN: return IRRN[w]
    if ' of ' in w: h, _, t = w.partition(' of '); p = plural(h); return p and p + ' of ' + t
    if ' ' in w: h, _, t = w.rpartition(' '); p = plural(t); return p and h + ' ' + p
    if w.endswith('is'): return None
    return es(w)

US = [('isation','ization'),('ise','ize'),('ising','izing'),('ised','ized')]
USW = {'analyse':'analyze','favourable':'favorable','neighbouring':'neighboring','programme':'program','marvellous':'marvelous','ageing':'aging',
       'neighbourhood':'neighborhood','endeavour':'endeavor','fulfil':'fulfill','judgement':'judgment','centre':'center','footpath':'path','rubbish':'trash','pavement':'sidewalk'}
ISE = {'recognise','organise','realise','utilise','authorise','minimise','finalise','summarise','emphasise','prioritise'}
def to_us(p):
    out = []
    for w in p.split(' '):
        for a, b in USW.items():
            if w == a or (w.startswith(a) and len(w) - len(a) < 3): w = b + w[len(a):]; break
        else:
            for x in ISE:
                st = x[:-2]
                if w.startswith(st) and w[len(st):] in ('se', 'ses', 'sed', 'sing'): pass
                if w.startswith(x[:-1]): w = x[:-2] + 'z' + w[len(x) - 1:]; break
        out.append(w)
    return ' '.join(out)

def compile_lex(src):
    table = {}
    for line in src.split('\n'):
        line = line.strip()
        if not line or line[0] == '#': continue
        kind, body = line.split(' ', 1)
        parts = re.split(r' \| ', body)
        words = [w.strip() for w in parts[0].strip().split('/')]
        c = {'next': [], 'nonext': [], 'prev': [], 'noprev': []}
        for p in parts[1:]:
            k, v = p.strip().split('=', 1)
            c[k.strip()].append(re.compile('(?:' + v.strip() + ')$'))
        head, alts = words[0], [w.lstrip('!') for w in words[1:]]
        if kind == 'x': rows = [(head, 'x', alts)]
        elif kind == 'n':
            rows = [(head, 'sg', alts)]
            if plural(head): rows.append((plural(head), 'pl', [plural(a) for a in alts]))
        else:
            H = verb(head); A = [verb(a) for a in alts]
            rows = [(H[f], f, [a[f] for a in A]) for f in 'bsg']
            rows.append((H['d'], 'D' if H['d'] == H['n'] else 'd', [(a['d'], a['n']) for a in A]))
            if H['d'] != H['n']: rows.append((H['n'], 'n', [a['n'] for a in A]))
        for s, f, al in rows:
            al = [a for a in al if a]
            if al: table.setdefault(s.split(' ')[0].lower(), []).append((s.lower().split(' '), f, al, c))
    for v in table.values(): v.sort(key=lambda r: -len(r[0]))
    return table

TOK = re.compile(r"\$?[A-Za-z0-9]+(?:[.,:][0-9]+)*(?:['-][A-Za-z0-9]+)*%?|\n\n|[^\sA-Za-z0-9]")

def tokenize(text):
    return [(m.group(0), m.start(), m.end()) for m in TOK.finditer(text)]

ANCONS = re.compile(r'(uni|use|usa|usu|uti|one|once|eu|ur[ie])', re.I)
def wants_an(w):
    if re.match(r'(hour|honest|honou?r|heir)', w, re.I): return True
    return w[0].lower() in 'aeiou' and not ANCONS.match(w)

def find_sites(text, table):
    """List of (start, end, [strings]); strings[0] is the original wording."""
    T = tokenize(text); low = [t[0].lower() for t in T]; n = len(T)
    american = len(re.findall(r'\b(?:\w+iz(?:e|ed|ing|ation)\b|\w*(?:color|neighbor|labor|harbor|center|favor|behavior|program)s?\b|\w+[^l]led labeled|meters?|gray)\b', text, re.I))
    british = len(re.findall(r'\b(?:\w+is(?:ed|ing|ation)\b|\w*(?:colour|neighbour|labour|harbour|centre|favour|behaviour|programme)\w*|metres?|grey)\b', text))
    sites = []; quote = False; i = 0
    qs = []
    for t in T:
        if t[0] == '\n\n': quote = False
        qs.append(quote)
        if t[0] == '"': quote = not quote
    while i < n:
        w = low[i]; hit = None
        if w in table and not qs[i]:
            start = i == 0 or T[i-1][0] in ('.', '!', '?', '\n\n', ':')
            cap = T[i][0][0].isupper()
            if not (cap and not start) and T[i][0][1:] == T[i][0][1:].lower():
                for s, f, alts, c in table[w]:
                    L = len(s)
                    if low[i:i+L] != s or any(T[i+k][0] != low[i+k] for k in range(1, L)): continue
                    j = i + L
                    nx = low[j] if j < n else '.'; nx = '.' if nx == '\n\n' else nx
                    if j < n and T[j][0][0].isupper() and f in ('sg', 'pl'): continue
                    nx2 = nx
                    pv = '.' if start else low[i-1]
                    if not all(r.match(nx) for r in c['next']) and c['next']: continue
                    if any(r.match(nx) for r in c['nonext']): continue
                    if c['prev'] and not all(r.match(pv) for r in c['prev']): continue
                    npx = [r for r in c['noprev'] if r.match(pv)]
                    if f == 'b':
                        if pv not in MODAL: continue
                        if npx and pv not in ('to', 'will', 'would', 'can', 'could', 'should', 'may'): continue
                    elif npx: continue
                    if f in ('s',) and (pv in DET - {'this'} or pv in ('.', ',') or cap): continue
                    if f == 's' and s[0] in NOUNY: continue
                    if f == 'sg' and pv in MODAL: continue
                    if cap and f in ('d', 'D', 'n', 'pl0'): continue
                    if s[0] == 'using': continue
                    if f == 'g' and pv in ('the', 'a', 'an', 'our', 'this', 'their'): continue
                    if f in ('g', 'd', 'D', 'n') and nx in ('area', 'team', 'phase', 'room'): continue
                    pv2 = low[i-2] if i > 1 else '.'
                    opts = []
                    for a in alts:
                        if isinstance(a, tuple):
                            if a[0] == a[1]: a = a[0]
                            elif f == 'd' or (pv in PRON and pv2 not in AUX): a = a[0]
                            elif pv in AUX or (pv.endswith('ly') or pv in ('not', 'also')) and pv2 in AUX or nx == 'by': a = a[1]
                            else: continue
                        if a == '0':
                            if start or nx in '.,': continue
                            opts.append(''); continue
                        us = to_us(a)
                        if us != a:
                            if american > british: a = us
                            elif british == 0: continue
                        opts.append(a)
                    # avoid echoing a word that is already close by
                    near = {x[:5] for x in low[max(0, i-9):i] + low[j:j+9] if len(x) > 3}
                    opts = [a for a in opts if not any(x[:5] in near for x in a.split(' ') if len(x) > 3)]
                    opts = [a for a in opts if a != ' '.join(s)]
                    if opts: hit = (j, opts, pv, cap); break
        if not hit: i += 1; continue
        j, opts, pv, cap = hit
        a0, b0 = T[i][1], T[j-1][2]
        orig = text[a0:b0]
        out = [orig]
        art = pv in ('a', 'an') and i > 0
        if art: a0 = T[i-1][1]
        for o in opts:
            if cap: o = o[0].upper() + o[1:]
            if o == '':
                if art or cap: continue
                out.append(None); continue
            if art:
                x = 'an' if wants_an(o) else 'a'
                if T[i-1][0][0].isupper(): x = x.capitalize()
                o = x + text[T[i-1][2]:T[i][1]] + o
            out.append(o)
        out[0] = text[a0:b0]
        if len(out) > 1: sites.append((a0, b0, out))
        i = j
    return sites

def render(text, sites, choice):
    r = []; p = 0
    for (a, b, o), c in zip(sites, choice):
        r.append(text[p:a]); s = o[c]
        if s is None: b += 1
        else: r.append(s)
        p = b
    r.append(text[p:]); return ''.join(r)

# ---------------------------------------------------------------- code
K = 18
LAM, WCARD, CAP, CCAP, H, LOW = 0.5, 0.4, 30, 6, 0.8, 0.1
_DETS = {'the', 'a', 'an', 'our', 'their', 'its', 'his', 'her', 'of', 'this'}

def norm(text):
    return re.sub(r'[ \t]+', ' ', re.sub(r'\s*\n\s*\n\s*', '\n\n', text.strip()))

def forms(w, kind):
    f = {w}
    if kind == 'n':
        p = plural(w); f |= {p} if p else set()
    elif kind == 'v': f |= set(verb(w).values())
    return f | {to_us(x) for x in f}

def contexts(src):
    """word form -> contexts in which a rule would swap it"""
    C = {}
    for line in src.split('\n'):
        if ' ' not in line: continue
        kind, body = line.split(' ', 1); parts = body.split(' | ')
        c = {'next': [], 'nonext': [], 'prev': [], 'noprev': []}
        for p in parts[1:]:
            k, v = p.strip().split('=', 1); c[k.strip()].append(re.compile('(?:' + v.strip() + ')$'))
        for w in parts[0].split('/'):
            for f in forms(w.strip().lstrip('!'), kind): C.setdefault(tuple(f.split(' ')), []).append((kind, c))
    return C

def WT(n): return 0 if n <= 0 else min(n, 1) + .35 * min(max(n - 1, 0), 3)

class Coder:
    def __init__(s, fam, ncard, key, ctx, K, lite=False):
        s.K, s.fam, s.nc, s.key, s.ctx = K, fam, ncard, key.strip().lower(), ctx
        s.map = {}; s.c = {}
        for sec in 'xvn':
            for i, (k, ws) in enumerate(fam):
                if k == sec:
                    for j, w in enumerate(ws):
                        for f in sorted(forms(w, k)): s.map.setdefault(tuple(f.split(' ')), (i, j))
        s.first = {}
        for k in s.map: s.first[k[0]] = max(len(k), s.first.get(k[0], 0))
        s.lite = None if lite else Coder(fam[:ncard], ncard, key, None, K, True)
    def ok(s, w, pv, nx):
        for kind, c in s.ctx.get(w, ()):
            if kind == 'n' and pv in MODAL: continue
            if kind == 'v' and len(w) == 1 and pv in _DETS: continue
            if (all(x.match(nx) for x in c['next']) and not any(x.match(nx) for x in c['nonext'])
                and all(x.match(pv) for x in c['prev']) and not any(x.match(pv) for x in c['noprev'])): return True
        return False
    def count(s, text):
        T = [m.group(0) for m in TOK.finditer(text)]; lo = [t.lower() for t in T]; n = len(T); i = 0; c = {}
        while i < n:
            step = 1
            if lo[i] in s.first:
                for m in range(min(s.first[lo[i]], n - i), 0, -1):
                    x = s.map.get(tuple(lo[i:i+m]))
                    if x:
                        pv = lo[i-1] if i else '.'; nx = lo[i+m] if i + m < n else '.'
                        if pv in ('\n\n', '!', '?', ':'): pv = '.'
                        if nx == '\n\n': nx = '.'
                        good = s.ctx is None or s.ok(tuple(lo[i:i+m]), pv, nx) and (T[i] == lo[i] or pv == '.')
                        c[x] = c.get(x, 0) + (1 if good else LOW); step = m; break
            i += step
        return c
    def sc(s, x):
        if x not in s.c:
            i = x[0]; n = len(s.fam[i][1]); head = s.fam[i][1][0]
            h = hashlib.shake_256(('%s:%s' % (s.key, head)).encode()).digest(2 ** s.K)
            w = np.frombuffer(h, np.uint8) % n
            for q in range(n): s.c[i, q] = (np.where(w == q, 1.0, -1 / (n - 1)) * (n - 1) ** .5).astype(np.float32)
        return s.c[x]
    def total(s, c, lim=10**9):
        t = np.zeros(2 ** s.K, np.float32)
        for x in sorted(c):
            if c[x] > 0 and x[0] < lim: t += WT(c[x]) * s.sc(x)
        return t
    def read(s, text, lim=10**9): return format(int(s.total(s.count(text), lim).argmax()), '0%db' % s.K)
    def embed(s, text, sites, bits, rounds=2):
        m = int(bits, 2); L = []
        def cc(t):
            c = s.count(t); c.update({('c',) + x: n for x, n in s.lite.count(t).items()}); return c
        cnt = cc(text)
        for a, b, o in sites:
            lo = max(0, a - 60); hi = min(len(text), b + 60)
            if lo: lo = text.find(' ', lo, a) + 1 or a
            r = []; base = None
            for q in o:
                b2 = b + 1 if q is None else b
                c = cc(text[lo:a] + (q or '') + text[b2:hi])
                if base is None: base = c
                r.append({x: c.get(x, 0) - base.get(x, 0) for x in set(c) | set(base) if abs(c.get(x, 0) - base.get(x, 0)) > 1e-9})
            L.append(r)
        ch = [0] * len(sites); T = s.total(s.count(text)); C = s.lite.total(s.lite.count(text))
        def mar(T, cap):
            z = T.copy(); z[m] = -99; mx = float(z.max()); y = z[z > mx - 9]
            v = float(T[m]) - mx - math.log(float(np.exp((y - mx) * H).sum())) / H
            return v if v < cap else cap + .1 * (v - cap)
        def obj(T, C): return mar(T, CAP) + (WCARD * mar(C, CCAP) if WCARD else 0)
        pen = lambda c: 0 if c == 0 else LAM * (1 + .25 * (c - 1))
        cur = obj(T, C)
        for _ in range(rounds):
            mv = False
            for i in range(len(sites)):
                old = L[i][ch[i]]; best = (cur - pen(ch[i]), ch[i], T, cnt, C)
                for c in range(len(L[i])):
                    if c == ch[i] or (c and not L[i][c]): continue
                    c2 = dict(cnt); T2 = T.copy(); C2 = C
                    for x in sorted(set(old) | set(L[i][c]), key=str):
                        c2[x] = c2.get(x, 0) - old.get(x, 0) + L[i][c].get(x, 0)
                        d = WT(c2[x]) - WT(cnt.get(x, 0))
                        if abs(d) > 1e-6:
                            if x[0] == 'c': C2 = C2 + d * s.sc(x[1:])
                            else: T2 += d * s.sc(x)
                    v = obj(T2, C2) - pen(c)
                    if v > best[0] + 1e-6: best = (v, c, T2, c2, C2)
                if best[1] != ch[i]: ch[i] = best[1]; T, cnt, C = best[2:]; cur = obj(T, C); mv = True
            if not mv: break
        return render(text, sites, ch), sum(c > 0 for c in ch)


LEX = r"""
x approximately/about/around/roughly | next=(\d.*|\$|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|half|one|a) | noprev=(the|at|was|is|to|of|an|a)
x approximately/roughly/about/around | next=(\d.*|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|half) | prev=(at|was|is|to|of)
x however/nevertheless/nonetheless | next=, | prev=\.
x however/nevertheless/nonetheless | next=, | prev=,
x therefore/consequently/accordingly/!as a result | next=, | prev=\.
x therefore/thus/consequently/!accordingly | noprev=\. | nonext=[,.]
x furthermore/moreover/additionally/in addition | next=, | prev=\.
x although/though/even though/!while | nonext=[,.] | noprev=(as|even)
x while/although/though/!whereas | prev=\. | next=(the|these|this|some|it|their|our|we|they|many|most)
x while/whereas/!although | prev=, | next=(the|these|this|some|it|their|our|we|they|many|most|others|those|a|two|three)
x despite/in spite of
x because of/owing to/as a result of/on account of/!due to
x due to/owing to/because of/!as a result of | prev=(,|delayed|largely|partly|mainly|primarily|likely|closed|lost|postponed|reduced|increased) | nonext=(finish|start|begin|complete|open|be|end|take|arrive|close|report|last|commence|run|go|return)
x due to/!caused by/!attributable to | prev=(is|was|were|are)
x because/since/!as | nonext=of | prev=(,)
x because/!since | nonext=(of|[,.]) | noprev=(,|precisely|is|was|only|partly|largely|simply)
x such as/including/!among them | prev=,
x for example/for instance | next=,
x in particular/especially/!notably | next=, | prev=,
x especially/particularly/!notably/!in particular | noprev=(is|was|were|are|be|been|not|a|an) | nonext=[.,]
x particularly/especially/!notably | prev=(is|was|were|are|be|been|a) | nonext=[.,]
x primarily/mainly/chiefly/principally/!mostly/!largely
x mostly/mainly/largely/!for the most part/!chiefly | nonext=[.,]
x largely/mainly/!mostly/!chiefly | nonext=[.,]
x significantly/considerably/substantially/markedly/!noticeably
x slightly/marginally/!somewhat/!a little | next=(more|less|higher|lower|better|above|below|longer|shorter|larger|smaller|different|warmer|cooler|behind|ahead)
x currently/presently/at present/!now/!0 | nonext=([.,]|under|in|at|on)
x currently/at present/presently | next=, | prev=\.
x recently/lately/!in recent weeks | prev=(have|has) | nonext=.*ed
x recently/!newly/!lately | next=.*ed | prev=(been|was|were|the|a)
x previously/!formerly/!earlier | nonext=[,.]
x subsequently/later/afterwards/!then | next=.*ed
x immediately/promptly/at once/!straight away | noprev=(almost|the|for|not) | nonext=(adjacent|to|after|following|before|next|apparent|below|above|clear|obvious|visible|available)
x quickly/rapidly/swiftly/!speedily
x frequently/often/regularly/!repeatedly | noprev=(more|most|how|as|less|too) | nonext=[.,]
x often/frequently/!regularly | noprev=(more|most|how|as|too) | nonext=[.,]
x generally/usually/typically/!normally/!on the whole/!broadly | nonext=(speaking|positive|good|constructive|accepted) | noprev=more
x normally/usually/!ordinarily/!typically | noprev=not
x typically/usually/generally/!normally/!as a rule
x usually/normally/generally/!typically
x occasionally/sometimes/at times/!now and then | nonext=[.,]
x sometimes/occasionally/at times | nonext=[.,]
x clearly/plainly/!evidently | next=(show|shows|showed|demonstrate|demonstrated|demonstrates|visible|marked|labelled|labeled|audible|indicate|indicates|need|needs)
x carefully/!with care/!closely/!thoroughly | next=(examined|inspected|checked|reviewed|monitored|studied|compared|recorded|measured|observed)
x closely/carefully | prev=(monitor|monitored|monitoring|examined|observe|observed|reviewed|review)
x entirely/wholly/completely/fully/!altogether | nonext=[.,]
x completely/entirely/totally/!wholly/!fully | nonext=[.,]
x fully/completely/entirely | nonext=(understand|aware|funded|support|automated|charged|committed|staffed|[.,])
x nearly/almost/close to/!just under | next=(\d.*|\$|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|half|one|a) | noprev=(the|a|an|of)
x nearly/almost/!virtually | next=(every|all|always|complete|completed|empty|identical|impossible|finished|full)
x more than/over | next=(\d.*|\$|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|half) | noprev=(no|not|the|spread|carried|held|by|passed)
x at least/no fewer than | next=(two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty|thirty|\d+)
x fewer than/under/!below | next=(\d.*|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty)
x additional/further/extra/!added | nonext=(to|information)
x further/additional/!more | next=(work|testing|research|information|funding|training|support|analysis|study|investigation|details|discussion|delays|damage|costs|monitoring|repairs|review|inspection|guidance|improvements|maintenance|tests|visits)
x many/numerous | noprev=(the|how|so|as|too|not|very|our|their|these|those) | nonext=(of|[.,])
x numerous/many/!a large number of | noprev=(the|these|our|their)
x several/a number of/!various | nonext=(of|hundred|thousand|times|weeks|days|months|years|minutes|hours|others|[.,]) | noprev=(the|these|our|last|past|after|for|within)
x a number of/several/various/!multiple
x various/several | nonext=(kinds|types)
x multiple/several/!various | nonext=(of|types)
x important/!significant/!valuable/!essential/!key | noprev=(more|most|is|was|are|less) | nonext=(to|that|for|because|[.,])
x important/essential/vital/crucial | prev=(is|was|are|were|be) | next=(to|that|for|because)
x crucial/vital/essential/critical/!key | noprev=(more|most|less)
x critical/crucial/vital | nonext=(of|infrastructure|failure|care|mass|path|component|condition|thinking|error|errors|incident|incidents|review)
x vital/essential/crucial/!important | nonext=signs
x essential/vital/crucial/!indispensable | nonext=(oil|oils|services|workers)
x significant/considerable/substantial | noprev=(statistically|most|more|very|less|not|a) | nonext=(difference|figures|risk|[.,])
x significant/considerable/substantial | prev=a | nonext=(difference|[.,])
x substantial/considerable/significant/!sizeable | nonext=(completion|and)
x considerable/substantial/significant/!appreciable
x major/!significant/!substantial | nonext=(road|roads|general|and|key|routes) | nonext=,
x main/principal/!primary/!central | nonext=(street|road|roads|entrance|hall|line|lines|building|gate|office|workshop|stage|library|switching|room|floor|contractor|campus|deck|lifting|site)
x principal/main/!leading | nonext=(contractor|investigator|engineer|of|at|and|architect|[.,])
x primary/main/principal | nonext=(school|schools|care|and|source|sources|barrier|education|election|treatment|contact|color|colour)
x large/!sizeable/!substantial | nonext=(scale|numbers|number|-)
x larger/bigger
x largest/biggest | nonext=(ever)
x small/modest/!limited | next=(group|increase|amount|budget|grant|team|reduction|improvement|fee|contribution|donation|number|change|investment|sum|gain|decrease|decline)
x modest/small | next=(reduction|increase|improvement|stipend|amount|fee|contribution|grant|decline|budget|sum|gain|annual|delay|investment)
x minor/small/slight/!modest | nonext=(injuries|injury|and|league|errors|[.,])
x slight/small/minor/!modest
x sufficient/enough/adequate | noprev=(a|is|was|be|are|not|were) | nonext=(to|for|[.,])
x sufficient/adequate/enough | prev=(is|was|be|are|not|were) | next=(to|for)
x appropriate/suitable/!fitting/!proper | noprev=(more|most|as|where)
x suitable/appropriate | nonext=habitat | noprev=(more|most)
x entire/whole/!full | prev=(the|an|our|this)
x whole/entire/!full | prev=(the|our|this) | nonext=(numbers|grain|of|,|\.)
x overall/general/!broad | next=(impression|condition|trend|picture|approach|aim|goal|pattern|atmosphere|mood)
x overall/!in general | next=, | prev=\.
x initial/first | prev=(the|our|their|an) | nonext=(and|condition|conditions|value|temperature|[.,])
x final/last/!closing | prev=(the|our|their) | next=(stage|phase|section|part|stop|step|day|item|week|visit|session)
x final/!concluding/!closing | next=(section|report|remarks|session)
x previous/earlier/!prior/!preceding | noprev=(the|than) | nonext=[.,]
x previous/preceding/!earlier/!prior | prev=the | next=(year|month|week|day|autumn|winter|summer|spring|quarter|season|decade|evening|night)
x following/!next/!subsequent | prev=the | next=(week|day|month|year|morning|spring|season)
x upcoming/forthcoming/!coming | prev=(the|our|this|for|an)
x annual/yearly | noprev=(semi|bi) | nonext=(report|general|leave|meeting)
x frequent/regular/!repeated | next=(visits|checks|inspections|updates|cleaning|use|maintenance|contact|meetings|delays|complaints)
x regular/!frequent/!routine | next=(checks|visits|inspections|updates|cleaning|maintenance|inspection|monitoring|contact|testing|observation)
x numerous other/many other
x difficult/hard/!tricky/!challenging | next=to | noprev=(more|most|it)
x difficult/challenging/!demanding/!tough | nonext=(to|for|[.,]) | noprev=(more|most|less)
x challenging/difficult/demanding | noprev=(more|most|less|was|by)
x clear/obvious/evident/!apparent | prev=(is|was|became|be|made|becoming|it) | next=that
x clear/distinct | next=(pattern|gradient|trend|difference|improvement|link|signs|evidence|patterns|need)
x evident/apparent/obvious/!clear | nonext=[a-z]+ly
x apparent/evident/obvious/!clear | prev=(became|was|is|be|immediately|more|become|also)
x visible/noticeable/!apparent | noprev=(both|barely|the|most|was) | next=(signs|damage|cracks|wear|improvement|difference|reduction)
x noticeable/marked | nonext=[.,]
x noticeably/markedly/!distinctly/!visibly
x encouraging/promising/!heartening/!positive | noprev=(by|in|of|and|are|is|was)
x promising/encouraging/!positive | noprev=(by|of|most|are|is)
x encouraging/promising/!positive/!heartening | prev=(is|are|was|were) | nonext=(the|people|residents|more|students)
x positive/encouraging/favourable | noprev=(a|is|false|and|been|gram|very|was) | next=(results|feedback|response|responses|signs|comments|reaction)
x strong/!robust/!solid/!firm | next=(support|foundation|evidence|case|commitment|interest|basis|argument)
x strong/!keen/!considerable | next=interest
x robust/sound/solid/!strong | nonext=(and|[.,])
x beneficial/helpful/useful/!valuable | noprev=(mutually|more|most)
x useful/helpful/!valuable | noprev=(more|most|particularly|especially) | nonext=(life|for|to|[.,])
x valuable/useful/!worthwhile/!helpful | noprev=(more|most|especially|particularly) | nonext=(to|and|samples|[.,])
x invaluable/extremely useful/!extremely valuable | noprev=(an|and|the)
x unexpected/unforeseen/!unanticipated/!surprise | noprev=(not|more|the)
x surprising/unexpected/!striking | prev=(a|was|is|more|most|the)
x initially/at first/!originally/!to begin with | nonext=(established|designed|built|constructed) | noprev=(was|were|is)
x originally/initially/!at first/!first | noprev=(,|the|as) | nonext=(built|designed|constructed|from|collected|founded)
x eventually/in time/ultimately/!in the end | nonext=[.,]
x finally/lastly/!last of all/!to finish | next=, | prev=\.
x finally/eventually/ultimately/!at last | prev=(was|were|we|and|had)
x meanwhile/!in the meantime/!at the same time | next=, | prev=\.
x at the same time/!meanwhile/!equally | next=, | prev=\.
x in conclusion/!to conclude/!in summary | next=, | prev=\.
x to conclude/in conclusion/!in summary | next=, | prev=\.
x in summary/overall/!in short/!in sum | next=, | prev=\.
x in contrast/by contrast/conversely/!on the other hand | next=, | prev=\.
x conversely/by contrast/in contrast/!on the other hand | next=, | prev=\.
x similarly/likewise/!equally/!in the same way | next=, | prev=\.
x specifically/!expressly/!particularly/!especially | next=(designed|for|to)
x as expected/!as anticipated/!as predicted | next=,
x in order to/!to
x so that/!in order that | noprev=,
x prior to/before/!ahead of/!in advance of
x before/prior to/!ahead of | next=(the|installation|construction|departure|any|our|work|winter|opening|completion|each)
x after/following | next=(the|a) | noprev=(shortly|soon|day|look|looking|days|week|weeks|months|year|years|month|immediately|and|or|before|named|hours|minutes|even|only|just|looked)
x following/after | prev=(,|\.) | next=(the|a|an|last|this|recent)
x during/!over the course of | next=(the|this|our) | noprev=(\.|only|except|even)
x near/close to | next=(the|a|our) | noprev=(very|too|so)
x adjacent to/next to/beside/!bordering | noprev=immediately
x beside/next to/alongside | next=(the|a|our)
x alongside/together with/along with/!beside | noprev=(running|\.|run|worked|working)
x along with/together with/alongside/!as well as | noprev=\.
x together with/along with/!alongside/!as well as | noprev=\.
x as well as/along with/together with/!in addition to | prev=(,)
x in addition to/besides/as well as/!on top of | prev=\.
x regarding/concerning/about | noprev=(is|are|was|were|and|matter)
x concerning/regarding/about | prev=(guidance|questions|information|decisions|details|concerns|complaints|discussions|rules|issues|data|particularly|comments|decision|discussion)
x with regard to/regarding/concerning/!as for
x according to/!based on | prev=\. | next=(the|our)
x across/throughout | next=(the|our) | prev=(residents|services|areas|sites|locations|used|farms|points|communities|spread|distributed|households|installed|schools|varied|conditions|consistent)
x beyond/outside | next=(our|the) | nonext=(that|this|them) | noprev=(move|moves|moving|go|well)
x beneath/under/below/!underneath
x beneath/under/!underneath | prev=(from|just|directly)
x toward/towards
x among/amongst | noprev=\.
x whether/!if | prev=(us|determine|decide|decided|see|asked|know|consider|considering|check|ask|understand)
x also/additionally/!in addition | prev=\.
x also/!0 | prev=(has|have|is|are|was|were|will|we|it|they|team|project|he|she|i) | noprev=(but)
x moreover/furthermore/additionally/in addition | next=, | prev=\.
x thoroughly/carefully/!in detail | noprev=(more|most)
x thorough/careful/detailed | noprev=(more|most)
x detailed/thorough/!full/!in-depth | next=(report|review|inspection|assessment|analysis|survey|study|investigation|examination|account|explanation|plan|breakdown|record)
x comprehensive/thorough/full/!complete/!wide-ranging | noprev=(more|most) | nonext=(school|insurance)
x complete/full | next=(report|record|picture|list|set|account|review|overhaul|breakdown|inventory|survey|replacement) | prev=(a|the)
x complex/complicated | nonext=(of|at|for|in|and|,|\.) | noprev=(the|housing|sports|leisure|more)
x simple/straightforward/!basic/!plain | noprev=(more|very|a) | nonext=(and|to|[.,])
x simple/straightforward/!basic | prev=a | nonext=(and|[.,])
x rapid/quick/swift/!fast | nonext=(transit|response|,)
x quick/rapid/brief/!swift | nonext=(to|and)
x brief/short | nonext=(and|[.,]) | noprev=(project|policy|design|overall|the project) | nonext=(is|for|on|to)
x short/brief | next=(break|report|introduction|presentation|discussion|visit|summary|talk|walk|briefing|meeting|video|conversation|description|tour|pause|statement)
x gradual/steady/!slow
x gradually/steadily/slowly/!bit by bit
x steadily/gradually/!consistently | nonext=[.,]
x stable/steady/!constant | noprev=(more|and) | nonext=(and|condition)
x constant/continuous/steady/!continual | next=(supply|noise|hum|backdrop|flow|monitoring|rumble|use|stream|pressure|attention|source)
x entirely new/completely new
x highly/very/extremely/!most | next=(effective|visible|valued|important|useful|successful|popular|detailed|recommended|relevant|sensitive|beneficial|encouraging|productive|informative)
x very/!extremely/!highly | noprev=(the|not|a) | next=(useful|important|positive|high|low|small|large|limited|dry|wet|cold|strong|close|clear|different|busy|helpful|successful|effective|old|few|good)
x extremely/very/!exceptionally/!highly
x relatively/comparatively/fairly/!reasonably
x fairly/reasonably/quite/!relatively | nonext=(and|[.,]) | noprev=(and|more)
x quite/fairly/!rather | next=(small|large|low|high|clear|common|different|limited|manageable|warm|cold|steep|noisy|old)
x likely/!probably | prev=(most|will|very|,) | next=(due|because|caused|be|need|require)
x probably/!most likely/!very likely/!in all likelihood | noprev=(is|was|are|will)
x likely/expected | prev=(is|are|was|were) | next=to
x unlikely/not expected | prev=(is|are|was|were) | next=to
x possible/!feasible/!practicable | prev=(where|as|if) | next=[.,]
x potential/possible | noprev=(the|full|great|has|have|its|their|of|this|economic|and|growth) | nonext=(to|of|for|and|energy|as|is|in|[.,])
x possible/potential | next=(solution|solutions|risk|risks|cause|causes|impact|impacts|hazard|hazards|problems|problem|sources|source|benefits|delays|issues|locations|sites|damage|improvements) | noprev=(every|the)
x adequate/sufficient/enough/!proper | noprev=(an|more|is|was|are|be|and|not) | nonext=(to|for|and|[.,])
x proper/correct/appropriate/!suitable | next=(maintenance|storage|handling|use|operation|disposal|equipment|procedure|training|installation|drainage|procedures|care)
x correct/!right/!proper | prev=(the|and) | next=(tasks|location|position|procedure|order|size|answer|way|equipment|tools)
x accurate/precise/!reliable | noprev=(more|most|an|and|is|less) | nonext=(and|[.,])
x accurately/precisely/!exactly/!correctly | nonext=(and|[.,])
x precisely/exactly | nonext=[.,]
x exactly/precisely | nonext=[.,]
x reliable/dependable/!trustworthy/!consistent | noprev=(more|most|and|less)
x consistent/steady | nonext=(with|and|[.,]) | noprev=(more|most|is|are)
x consistently/!steadily/!reliably | noprev=(more|and) | nonext=[.,]
x broad/wide | next=(range|variety|array|spectrum)
x wide/broad/!large | next=(range|variety|array|spectrum)
x broader/wider | nonext=[.,]
x wider/broader | next=(community|public|area|benefits|project|issues|context|audience|network|issue|region|programme|program|plan)
x widespread/extensive/!general/!broad | noprev=(more|most)
x extensive/!wide-ranging/!substantial | noprev=(more|most|an|less)
x numerical/numeric
x local/!nearby/!neighbourhood | next=(shops|businesses|farms|schools|farmers|stores)
x nearby/neighbouring/!surrounding | next=(residents|homes|houses|properties|streets|farms|buildings|villages|communities|areas|fields|businesses|gardens)
x surrounding/neighbouring/nearby | next=(area|areas|homes|properties|streets|farms|villages|communities|fields|neighborhoods|neighbourhoods|buildings|counties)
x safely/!securely | nonext=(and|[.,])
x urgent/pressing | noprev=(more|most|an|and|is|less) | nonext=(and|care|[.,])
x immediate/!prompt/!urgent | next=(attention|action|repair|repairs|response)
x urgently/!as a matter of urgency/!without delay | nonext=(needed|required|need)
x serious/severe/!grave/!significant | noprev=(more|most|less|is|a) | nonext=(and|about|injury|[.,])
x serious/severe/grave/!significant | prev=a | nonext=(and|[.,])
x severe/serious/!acute/!heavy | nonext=(weather|and|flood|storm|storms|drought|thunderstorms|[.,]) | noprev=(more|most|less)
x severely/badly/seriously/!heavily | next=(damaged|affected|degraded|corroded|worn|limited|restricted)
x poor/!unsatisfactory/!inadequate/!substandard | next=(condition|drainage|lighting|ventilation|visibility|maintenance|quality)
x inadequate/insufficient/!poor/!deficient | noprev=(an|is|was|are|and) | nonext=(and|[.,])
x insufficient/inadequate/!not enough | noprev=(an|is|was|are|and)
x necessary/needed/required | prev=(is|are|was|were|be|as|if|where|when|the) | nonext=(to|for)
x necessary/essential/!required | prev=(is|are|was|were|be) | next=(to|for)
x aware/conscious/!mindful | prev=(are|be|am|is|were) | next=(of|that)
x eager/keen/!anxious | next=to
x keen/eager | next=to
x willing/prepared/!ready/!happy | next=to
x prepared/ready/willing | prev=(is|are|be|am|were) | next=to | noprev=been
x grateful/thankful/!appreciative | next=(for|to)
x pleased/glad/happy/!delighted | next=(to|that)
x happy/glad/pleased | next=to | prev=(be|am|are|is)
x confident/certain/!sure | next=that
x impressed/struck | prev=(was|were|particularly|especially|am) | next=by
x impressive/!striking/!remarkable | noprev=(more|most|an) 
x remarkable/striking/!notable/!impressive | noprev=(more|most)
x remarkably/surprisingly/!strikingly/!notably | nonext=[.,]
x notable/noteworthy/!significant/!striking | noprev=(more|most)
x notably/!particularly/!in particular/!especially | prev=, | noprev=most
x interesting/!intriguing | noprev=(more|most|an|and|is|was|be)
x common/!frequent/!widespread/!usual | prev=(most|more) | nonext=(species|name|and)
x common/!typical/!frequent | prev=(a) | next=(problem|issue|cause|complaint|occurrence|feature|mistake|theme)
x various types of/several kinds of/different kinds of
x types of/kinds of/!sorts of | nonext=(\d+)
x type of/kind of/!sort of
x key/!important/!central/!main | noprev=(a|low|major|the|same|public|private|card|and) | next=(factor|areas|findings|points|issues|elements|part|role|features|components|objectives|stakeholders|lessons|priorities|questions|milestones|concerns|challenges|aspects|goals)
x key/main/!central/!chief/!principal | prev=(the|our|its) | next=(factor|areas|findings|points|issues|elements|features|components|objectives|lessons|priorities|questions|concerns|challenges|challenge|aspects|goals|finding|issue|lesson|risk|objective|concern|question|advantage)
x unique/distinctive/!special/!singular | noprev=(more|most|a) | nonext=(to|,)
x original/!initial/!first | next=(plan|schedule|estimate|budget|proposal|timetable|target|design|investment|plans|estimates|timeline)
x ongoing/continuing/!continued/!current | noprev=(an|is|are|and)
x continued/ongoing/continuing/!sustained | prev=(our|the|your|for|and|request) | next=(support|care|monitoring|investment|maintenance|success|commitment|cooperation|interest|work|funding|attention)
x sustained/continued/!steady | next=(effort|support|attention|commitment|investment|funding)
x overly/too/!excessively
x simply/merely/just/!only | noprev=(quite|very|more|and) | nonext=[.,]
x merely/simply/only/just | noprev=and
x only/!just/!merely | next=(\d+|one|two|three|four|five|six|seven|eight|nine|ten|twelve|a|minor|small|partial) | prev=(was|were|had|has|with|reached|is|are|have|took|found|contained|received|about)
x solely/only/exclusively/!purely | noprev=(not|not)
x roughly equal/about equal
x fortunately/thankfully/!happily/!luckily | next=,
x unfortunately/regrettably/!sadly | next=,
x interestingly/!notably/!curiously/!strikingly | next=,
x importantly/!significantly/!crucially | prev=(more|most)
x annually/each year/every year/!yearly | nonext=\w+ed
x each year/every year/annually | nonext=(of|\w+ed)
x each/every | next=(month|week|day|session|morning|evening|season|spring|autumn|summer|winter|visit|participant|student|visitor|site|room|station|household|packet|container|unit|section) | noprev=(for|of|and|two|three|four|five|six|hours|times|between|minutes)
x every/each | next=(month|week|day|session|morning|evening|season|spring|autumn|summer|winter|visit|participant|student|visitor|site|room|station|household|unit|section) | noprev=(almost|nearly|virtually|of|and|for|not)
x whenever/!each time/!any time | nonext=(possible|necessary)
x beforehand/in advance
x in advance/beforehand | nonext=of
x at the end of/!at the close of | next=(the|each|this) | prev=(,|\.|report|work|project|meeting|complete|scheduled)
x at the beginning of/at the start of
x at the start of/at the beginning of
x the majority of/most of/!the bulk of | next=(the|our|these|its|their|this)
x most of/the majority of/!much of | next=(the|our|these|its|their) | noprev=(make|making|for|on|and)
x a range of/a variety of/!a selection of
x a variety of/a range of/!a mix of
x a wide range of/a broad range of/a wide variety of
x on behalf of/!for | prev=(writing|you|write|speaking)
x in response to/!in answer to/!following
x in line with/consistent with/!in keeping with/!in accordance with
x consistent with/in line with/!in keeping with | prev=(is|are|was|were|broadly|,)
x in accordance with/in line with/!in keeping with/!under
x with the exception of/except for/apart from/!other than
x except for/apart from/!other than
x apart from/aside from/except for/!other than
x instead of/rather than/!in place of
x rather than/instead of/!as opposed to | next=(a|the|an|\w+ing|simply|on)
x not only/!not just
x due to be/!expected to be/!set to be | prev=(is|are|was|were)
x scheduled to/due to/expected to/!set to | prev=(is|are|was|were)
x in place/!in operation/!in force | prev=(already|is|are|now|currently)
x in the event of/!in case of
x on track/on schedule/!on course | prev=(remains|is|remained|are|remain|project|currently|broadly)
x on schedule/on time/!as planned | prev=(concluded|completed|finished|remain|remains|delivered)
x at this stage/!at this point/!for now | next=[.,]
x to date/so far/!thus far/!up to now | next=[.,]
x so far/to date/!thus far/!up to now | next=[.,] | noprev=(as|and)
x as soon as possible/!at the earliest opportunity/!without delay
x in the coming/over the coming/!during the coming | next=(weeks|months|year|years|days)
x over the next/!in the next/!during the next/!over the coming | next=(few|two|three|six|several|weeks|months)
x over the past/!over the last/!during the past/!in the past | next=(few|two|three|six|several|week|month|year|decade|five|ten)
x for the past/!for the last/!over the past
x over the last/over the past/!during the last/!in the last | next=(few|two|three|six|several|week|month|year|decade|five|ten)
x close to/near | next=(the|a|our) | noprev=(very|so|too)
x opposite/facing/!across from | next=the | noprev=(the|is|was)
x located/situated/!positioned | next=(in|at|on|near|within|along|beside|approximately|just|behind|directly|between|next)
x situated/located/!positioned | next=(in|at|on|near|within|along|beside|approximately|\d+|just|behind|directly|between|next)
x known as/called/!referred to as | prev=(condition|locally|is|process|,|area|system)
x called/known as/!named | prev=(bean|variety|system|a|project|programme|area|process|device|plant|,)
x aimed at/!directed at/!intended for | next=\w+ing
x intended to/meant to/designed to/!there to | prev=(is|are|was|were)
x designed to/intended to/meant to | prev=(is|are|was|were|specifically|,|programme|program|system)
x in need of/!requiring/!needing | next=(repair|replacement|attention|maintenance|further|urgent|some)
x able to/!in a position to | prev=(is|are|be|was|were) | next=(provide|offer|support|begin|observe|make|continue|complete)
x unable to/not able to/!in no position to | prev=(is|are|be|was|were)
x aging/ageing
x in detail/!at length/!in depth/!thoroughly | prev=(discussed|explained|described|examined|reviewed)
x per year/a year/!each year/!annually | nonext=(per)
x per week/a week/!each week/!weekly
x per month/a month/!each month
x per day/a day/!each day/!daily
x older/!elderly | next=(residents|people|visitors|adults)
x elderly/older | next=(residents|people|visitors|adults|resident)
x young people/!youngsters/!younger people/!the young | noprev=(the|many|for)
x quiet/calm/!peaceful | noprev=(the|to|and) | nonext=(hours|time|zone|and|[.,])
x early/!initial | next=(results|findings|stages|indications|signs|stage|estimates|feedback)
x preliminary/initial/early | next=(results|findings|data|assessment|analysis|estimates|figures|work|observations|estimate|comparisons|calculations|conclusions) | noprev=a
x provisional/preliminary/!tentative | next=(agreement|results|estimate|figures|findings|date|schedule|costs|plan)
x provisionally/tentatively | next=(scheduled|planned|set|agreed|booked)
x permanent/!lasting/!fixed | next=(solution|repair|damage|improvement|change)
x temporary/interim/!short-term/!stopgap | next=(solution|measure|measures|arrangement|arrangements|fix|repair|repairs|closure)
x lasting/enduring/!long-term | next=(benefits|impact|impression|value|benefit|effect|legacy|change|neighbourhood)
x expensive/costly | noprev=(more|most|an|less)
x costly/expensive | noprev=(more|most|a|less)
x inexpensive/low-cost/!affordable | noprev=(an|and)
x old/!ageing | next=(equipment|pipes|pump|system|boiler|machinery|roof|wiring)
x modern/!up-to-date/!contemporary/!current | prev=(meet|a|the|with|more|and|of) | next=(standards|equipment|methods|system|systems|technology|requirements|techniques|facilities)
x current/present/existing | next=(system|arrangements|arrangement|situation|condition|equipment|layout|location|site|state|schedule|contract|structure|policy|facilities|design|practice|approach|level|levels|standards) | noprev=(electric|water)
x existing/current/present | next=(system|arrangements|arrangement|equipment|layout|location|structure|policy|facilities|design|practice|footprint|pump|building|contract|procedures|rules) 
x subsequent/later/!following/!further | nonext=to | noprev=(a|and)
x formal/official | next=(agreement|approval|request|response|notice|complaint|permission|guidance|opening|requests|support|notification|report|policy|warning|statement|data)
x official/formal | next=(agreement|approval|request|response|notice|complaint|permission|guidance|opening|notification|statement|policy)
x informal/!casual/!unofficial | next=(system|discussions|conversation|conversations|meeting|discussion|arrangement|interviews|survey|gathering)
x straight/directly/!right | next=to | prev=(went|go|goes|moved|sent|lead|leads|return)
x directly/!straight/!in person | next=to | prev=(speak|report|reported|spoke|sent|written|reports)
x in person/face to face | next=[.,]
x substantially/considerably/significantly/!markedly | nonext=(complete|completed)
x considerably/significantly/substantially/!markedly
x sharply/steeply/!markedly/!abruptly | prev=(rose|fell|risen|fallen|increased|declined|dropped|decreased|rise|drop|increase)
x greatly/considerably/!significantly/!very much | nonext=[.,]
x potentially/possibly | noprev=(a|and|the|are|is)
x perhaps/possibly/!maybe | noprev=(\.|,)
x together/!jointly/!collectively | prev=(work|working|worked) | nonext=(with|to|on)
x jointly/together/!collectively | next=(by|with) | noprev=and
x again/once more/!once again | next=[.,] | noprev=(once|and|then|never)
x now/!currently | prev=(is|are|it|has|which|and) | next=(contains|includes|operational|open|complete|covers|serves|holds|in|being|operates|running|stands|available|beginning|houses|provides|supports|attracts)
x today/!now/!at present/!nowadays | next=, | prev=\.
x still/!yet | prev=(has|have) | next=not
x previously unknown/hitherto unknown
x straightforward/simple/uncomplicated | noprev=(more|most|relatively|fairly)
x hands-on/practical | nonext=(and|,) | noprev=(more|most|,)
x practical/!workable/!realistic/!sensible | next=(solution|approach|measures|steps|options|step|option|improvements|advice)
x realistic/!sensible/!reasonable | next=(expectations|budget|schedule|target|timetable|plan|approach)
x reasonable/sensible/fair/!acceptable | next=(approach|price|cost|balance|level|compromise|request|solution|step|request)
x possible to/feasible to | prev=(be|is|was|not|been)
x suspected/!thought/!believed | next=to
x reduced/lower/!decreased | next=(costs|noise|demand|levels|waste|energy|consumption|traffic|risk|emissions) | noprev=(has|have|had|we|and|be|been|was|also|significantly|which|that)
x increased/higher/!greater/!rising | next=(costs|demand|noise|traffic|levels|pressure|annoyance|use|risk|usage|attendance|participation) | noprev=(has|have|had|we|and|be|been|was|also|significantly|which|that)
x higher/!greater/!increased | next=(costs|demand|levels|risk|cost|prices|attendance|flow|rate|rates)
x heavy/!intense/!substantial | next=(use|rain|rainfall|traffic|demand)
x hot/!very warm | next=(weather|summer|day|days)
x cooler/!colder | next=(weather|months|air|temperatures)
x damaged/!broken/!defective | next=(sections|tiles|panels|equipment|section|fence|pipes|boards|slates|seals|parts) | noprev=(was|were|had|has|be|been)
x faulty/defective/!malfunctioning | noprev=(is|was|a|were)
x defective/faulty | noprev=(is|was|a)
x unsafe/dangerous/hazardous | noprev=(an|is|and) | nonext=(goods|waste|[.,])
x dangerous/hazardous/unsafe | noprev=(more|most|a|potentially|is) | nonext=(goods|waste|[.,])
x harmful/damaging | noprev=(more|most|a|and)
x available/!on hand/!accessible | prev=(is|are|be|was|were|made) | next=(to|for|at|on)
x responsible for/in charge of | prev=(is|are|be|was|were|person|team|staff|officer)
x cautious/careful | nonext=(and|,)
x voluntary/unpaid | next=(work|basis|roles|role)
x noisy/loud | noprev=(more|most|the|and)
x loud/noisy | noprev=(more|most|and|out)
x cherished/treasured/much-loved | noprev=most
x wonderful/marvellous/!delightful | noprev=most
x excellent/very good/!outstanding/!first-rate | noprev=(an|and|the|is|was)
x enjoyable/!pleasant/!agreeable | noprev=(more|most|an|and)
x dedicated/committed | next=(volunteers|staff|group|team|members|residents|volunteer|people)
x enthusiastic/!keen/!eager | next=(volunteers|response|support|participation|students|members|residents|audience)
x qualified/!trained/!competent | next=(person|staff|electrician|engineer|professional|instructor|technician|contractor|professionals) | noprev=a
x experienced/!seasoned/!skilled | next=(staff|volunteers|contractor|members|gardener|gardeners|team|technicians|volunteer|operators) | noprev=(an|have|has|had|we)
x inaccessible/!out of reach/!hard to reach | noprev=an
x manageable/!modest | prev=(quite|remain|remains|more|is|are|be)
x identical/!exactly alike/!the same | next=[.,]
x different/!separate/!distinct | next=(types|locations|areas|sites|groups|stages|sections|parts) | noprev=(very|the|many|of|quite)
n result/outcome/!finding | next=(of|from) | noprev=(a|as|direct|and)
n outcome/result
n goal/aim/objective/!target | nonext=(post|line|at|to|of|[.,]) | noprev=career
n objective/aim/goal/!purpose | noprev=(an|more|our)
n aim/goal/objective/!purpose | prev=(the|our|main|its|primary|overall|principal|this)
n purpose/aim/objective | prev=(the|our|main|its|primary) | nonext=(of|built)
n issue/problem/matter | prev=(this|the|these|primary|main|our|major|several|that|technical|minor|structural|other|serious|maintenance|any|addressing|those|two|three|key|drainage|safety) | nonext=(of|a|an|the)
n problem/issue/difficulty | noprev=(no|the|health) | nonext=(solving|-)
n concern/!worry | prev=(primary|main|raised|raise|their|several|these|residents|expressed|those|some|our|any|safety|serious)
n challenge/difficulty | prev=(main|key|this|the|logistical|these|several|significant|primary|major|biggest|greatest|its|other|one|main|technical) 
n difficulty/problem/challenge | noprev=(with|without|of|some|little|great)
n advantage/benefit/!strength | noprev=(an|take|taking|full|taken|the) | nonext=of
n benefit/advantage/!gain | noprev=(to|will|would|also|could|can|directly|unemployment|the) | nonext=(from|of|to|the|both|all|our)
n drawback/disadvantage/!shortcoming
n opportunity/chance | next=to | noprev=(an|equal|every)
n chance/opportunity | next=to | noprev=a
n improvement/enhancement | noprev=(an|in|of|and|for|some) | nonext=(grant|in|works)
n reduction/decrease | next=in
n decrease/reduction | next=in | noprev=(to|will|would)
n decline/decrease/drop/!fall | next=in | prev=(a|the|slight|sharp|steady|gradual|significant|marked)
n increase/rise/!growth | next=in | prev=(an|the|slight|sharp|steady|gradual|significant|marked|modest|small|this)
n rise/increase | next=in | prev=(a|the|slight|sharp|steady|gradual|significant|marked|modest|small|this)
n area/!zone/!section | prev=(monitored|affected|these|three|two|four|five|several|storage|planting|this|designated|wet|separate|outdoor|receiving|exposed|damaged) | nonext=of
n section/part/portion/!stretch | next=of | noprev=(the|cross|this|final)
n portion/part/section | next=of
n location/site | noprev=(the|exact|precise|filming|geographic|current|their|its|in) | nonext=(information|data|of|-|,)
n place/!spot/!location | next=to | prev=(a|safe|good|quiet)
n vicinity/area/!neighbourhood | prev=(the|immediate)
n phase/stage | noprev=(three|single|deployment|two|out|to) | nonext=(out|one|two|1|2|i|ii|in)
n stage/phase | prev=(next|final|first|this|second|early|each|initial|later|planning|third|current|design) | nonext=(and|door)
n measure/step/!precaution | prev=(these|safety|additional|further|several|such|following|temporary|preventive|simple|of|other|precautionary) | nonext=(of|the|to)
n method/approach/technique | noprev=(the|test|teaching) | nonext=(and|statement|,)
n approach/!strategy | noprev=(to|will|would|we|they|the|as|could|an|and) | nonext=(to|the|and) | nonext=(its|a|our|this|their)
n procedure/process/!practice | noprev=(operating|standard|disciplinary|a|emergency|safety|scientific) | nonext=(and|for)
n requirement/need | noprev=(legal|statutory|meet|the|meets) | nonext=(of|to|and)
n need/requirement/!demand | next=for | noprev=(no|a|without|is|we|they|will|would|may|in|also)
n assessment/evaluation/!appraisal/!review | noprev=(an|risk|impact|environmental|needs|initial) | nonext=(of|and)
n evaluation/assessment/!appraisal/!review | noprev=(an|and) | nonext=and
n examination/inspection/!check | noprev=(an|school|medical) | nonext=(board|room)
n inspection/examination/!check | noprev=(an|and|annual|safety|council|the|former|to|quarterly|scheduled) | nonext=(schedule|and|pit|report|team|visit|regime|,|\.)
n observation/!finding/!remark | prev=(these|our|early|initial|key|following|several|main|important|interesting|preliminary)
n finding/result | prev=(initial|key|main|these|our|preliminary|the|following|its|survey|physical)
n conclusion/!finding/!judgement | prev=(our|main|this|these|following|initial)
n suggestion/recommendation/proposal/!idea
n recommendation/suggestion/proposal | noprev=(the|a|formal)
n proposal/plan/suggestion/!scheme | noprev=(the|a|this|formal|planning|grant) | nonext=(is|form)
n plan/proposal/!scheme | prev=(this|our|the|these|current|earlier) | nonext=(to|for|is|was|and|of|,) 
n response/reaction/!reply | next=to | prev=(the|positive|public|their|overall|initial|community)
n feedback/!comments/!responses | prev=(positive|the|received|visitor|participant|some|their|public|resident|from|this|collect|encouraging) | noprev=(this|the) | nonext=(is|was|has|form|forms|loop|and)
n participant/!attendee/!person taking part | prev=(the|all|many|several|most|some|each|every|for|other|by|of)
n attendee/participant | noprev=an
n visitor/guest | prev=(all|many|several|most|some|each|every|for|other|by|of|to|the|welcome|welcomed) | nonext=(numbers|centre|center|from|experience|and)
n member of staff/staff member/!employee
n staff member/member of staff/!employee | prev=(one|a|the|another|each|every)
n staff members/members of staff/!employees
n employee/worker/staff member/!member of staff | noprev=an
n colleague/!co-worker | prev=(my|our|their|his|her|several|two)
n discussion/conversation/talk | next=with | noprev=(for|under|further|to|a)
n conversation/discussion/!exchange | next=with
n meeting/!session/!gathering | prev=(community|public|next|first|this|monthly|evening|weekly|planning|that|follow-up)
n gathering/event/!meeting | prev=(community|social|public|informal|annual)
n event/gathering | prev=(community|social|public)
n visit/trip | next=(was|to) | prev=(our|the|this|field|first|recent|school)
n trip/visit | noprev=(field|round|to|boat|return) | prev=(our|the|this)
n field trip/!field visit/!site visit
n damage/harm | prev=(further|serious|potential|cause|causing|any|prevent|possible|significant|more|lasting|avoid|without) | nonext=(to|and|or|from)
n fault/defect/!problem | noprev=(at|the|their|to) | nonext=(line|with)
n defect/fault/!flaw | noprev=(the|commissioning)
n error/mistake/!inaccuracy | noprev=(an|and|human|recognition|of|measurement|in|character|or|circulation) | nonext=(margin|bars|rate|rates|and|,)
n mistake/error | noprev=(a|by)
n incident/event/!episode | prev=(this|that|the|these|such|any|each|recent) | nonext=(report|log|room|reports)
n cause/reason/!source | next=(of|for) | noprev=(to|will|would|may|can|could|root|the|good|common)
n reason/cause | next=for | noprev=(the|good|main)
n effect/impact/!influence | prev=(the|positive|negative|significant|full|noticeable|no|any|this|lasting|cumulative|some) | noprev=(in|the|side) | nonext=(and|a|as)
n impact/effect | prev=(the|positive|negative|significant|full|economic|environmental|no|any|its|their|lasting|potential|wider|this|visual) | nonext=(and|assessment|assessments|the|statement|of|crusher|point)
n consequence/result/!effect/!implication | noprev=(a|as|in|of|any)
n factor/!element/!consideration | prev=(these|important|key|other|several|several|main|contributing|external|environmental|another|this)
n component/part/element | noprev=(electronic|electrical|and) | nonext=(and|failure)
n aspect/!part/!element/!feature | next=of | noprev=(an|the)
n role/part | next=in | prev=(important|key|vital|significant|crucial|central|essential|a|major|valuable|useful|active)
n responsibility/duty/!task | prev=(clear|these|monthly|their|specific|main|additional|his|her|our|daily|those) | nonext=(for|to|of)
n duty/responsibility/!task | prev=(clear|these|their|specific|main|additional|his|her|our|daily|general)
n task/job | prev=(first|this|the|these|certain|routine|next|main|our|correct|specific|difficult|other|each|following|small|maintenance|essential|remaining|simple|basic|cleaning|heavy) | nonext=(force|of|and)
n assistance/help/support/!aid | noprev=(technical|financial|for|and|further) | nonext=(dog|in|and)
n support/!assistance | prev=(their|your|financial|professional|community|additional|continued|further|ongoing|volunteer|municipal|initial|practical|council's|for|and) | next=(from|and|for|in|of|which|[.,]) | noprev=(for|and|technical|to)
n guidance/advice/!direction | noprev=(the|and|written|under|training|parental|clear) | nonext=(document|note|notes|and)
n advice/guidance/!counsel | noprev=(the|and|legal|medical) | nonext=(and)
n agreement/!understanding | prev=(provisional|informal|initial)
n collaboration/cooperation/partnership/!joint work | next=with | noprev=(a|the)
n cooperation/collaboration/!teamwork | noprev=(a|of|and|the) | nonext=(and|agreement)
n effort/work/!endeavour | prev=(volunteer|their|our|these|restoration|conservation|considerable|maintenance|mitigation|cleaning|outreach) | next=(of|is|has|will|by|and|to|with|[.,]) | noprev=(their|these)
n task list/!list of tasks
n amount/quantity/!volume | next=of | noprev=(the|an|certain|large|small|defined|manageable)
n quantity/amount | next=of | noprev=(the|and)
n accumulation/build-up/!buildup | next=of
n shortage/lack | next=of
n lack/shortage/!absence | next=of | prev=(a|the|this|current)
n absence/lack | next=of | noprev=(in|an)
n price/cost | prev=(the|total|purchase|material|high|rising|average|market|unit) | nonext=(changes|list|and|of|increases|tag|increase)
n expense/cost/!outlay | noprev=(an|travel|and) | nonext=(and|report|claims)
n expenditure/spending/!outlay | noprev=(capital|an|and) | nonext=(and|has|have|is|was|of)
n funds/money/!funding | noprev=(the|reserve|with|of) | nonext=(from|are|were|have|and|and)
n fee/charge | noprev=(entry|entrance|a) | nonext=(for|of)
n estimate/!projection/!calculation | prev=(initial|current|our|early|these|conservative|latest|approximate|preliminary) 
n timetable/schedule/!timeline | noprev=(bus|train|school)
n schedule/timetable/!programme | prev=(the|our|original|current|revised|new|this|proposed|cleaning|maintenance|recovery|updated|inspection|annual|regular|weekly|watering|a|detailed) | nonext=(is|for|of|and)
n timeline/schedule/timetable | noprev=(a|historical|interactive)
n delay/!hold-up/!setback | prev=(this|further|short|slight|week|any|unexpected|such|minor|the|some|significant|possible|these|of) | nonext=(of|in|and)
n period/!spell/!stretch | prev=(dry|brief|short|cold|wet|long|busy|warm|hot|quiet|prolonged)
n beginning/start | prev=(the) | next=of | noprev=(at|from)
n start/beginning | prev=(the) | next=of | noprev=(at|from)
n construction/building | next=of | prev=(the|for|during|before|after|since)
n establishment/creation/!setting up | next=of | prev=(the|for|and)
n creation/establishment/!development | next=of | prev=(the|for|and)
n expansion/!enlargement/!extension | next=of | prev=(the|further|possible|proposed)
n trend/pattern/!tendency | noprev=(this|the|and|market) | nonext=(line|of|and|is|in|analysis)
n pattern/trend | prev=(this|temporal|clear|the|similar|these|overall|seasonal|consistent|same) | nonext=(of|is|on|was|in)
n variation/difference/!fluctuation | prev=(seasonal|these|temperature|regional|this|significant|the|small|slight|such|considerable|some|local|natural) | nonext=(is|and|on|of)
n difference/!contrast/!distinction | next=between | prev=(a|the|clear|marked|significant|notable|main|noticeable|key|striking|this|these)
n fluctuation/variation/!swing | noprev=(power|and|voltage)
n evidence/!signs/!indications | next=(of) | prev=(contained|found|showed|no|saw|clear|shows|some|visible|with|is|as)
n sign/indication/!evidence | next=of | noprev=(a|early|vital|the|no|visible)
n indication/sign | next=(of|that) | noprev=an
n symptom/sign/!indication | next=of
n example/!illustration/!instance | prev=(good|clear|notable|excellent|striking|practical|this|another|useful)
n example/instance/!case | next=of
n variety/type | prev=(crop|traditional|different|these|local|heritage|those|new|several|bean|apple|plant|tomato|older|rare|other|resistant|hardy|unusual)
n surroundings/environment/!setting | noprev=(the|its|and)
n environment/surroundings/!setting | prev=(safe|natural|clean|local|pleasant|quiet|welcoming|working|immediate|relaxed)
n atmosphere/mood/!feel | prev=(the|friendly|relaxed|overall|positive|lively|a|general|welcoming|warm) | nonext=(and)
n spirit/sense | next=of | prev=(a|wonderful|strong|great|the|real|genuine|good)
n sense/feeling | next=of | prev=(a|wonderful|strong|great|real|genuine|good|clear|the)
n rubbish/litter/!waste | noprev=(and|for|of) | nonext=(collection|bin|bins|and|removal)
n litter/rubbish | prev=(remove|collect|collected|of|removed|removing|collecting|the|identify|less|some|more|for) | nonext=(bin|bins|picking|picker|pickers|pick|tray|trays|and)
n debris/!rubbish/!waste | prev=(plant|removed|remove|and|of|removing|accumulated|fallen|loose|other|construction|any)
n garden/!plot | prev=(vegetable)
n shop/store | noprev=(machine|the|to|work|paint|repair|coffee) | nonext=(floor|front)
n store/shop | prev=(local|grocery|several|retail|corner|hardware|nearby)
n car/vehicle | prev=(parked|private|passing|of|the|passenger|by|most|many|fewer|electric) | nonext=(park|parking|parks|wash|share|s)
n vehicle/car | prev=(parked|passing|private|electric) | nonext=(movements|charging|access)
n path/!footpath/!track/!walkway | prev=(gravel|main|the|muddy|narrow|this|woodland|garden|uneven) | nonext=(to|forward|of|and)
n pavement/!footway | prev=(the|uneven|narrow|broken)
n street/road | prev=(residential|surrounding|the|nearby|neighbouring|adjacent|this|side|busy|quiet|narrow|these) | nonext=(is|food|lighting|light|lights|furniture|and|art|parking|,|trees|level|cleaning|vendors)
n home/house | prev=(residential|surrounding|nearby|older|neighbouring|occupied|other|new|many|adjacent|local|these|several) | nonext=(and|owner|page|town|office)
n house/home | prev=(residential|surrounding|nearby|older|neighbouring|occupied|other|new|many|adjacent|local|these|several) 
n dwelling/home/!house/!property | noprev=(the|and)
n property/home/building/!house | prev=(residential|surrounding|nearby|neighbouring|adjacent|affected|occupied|private|adjoining|these|other|several|many|local) | noprev=(private|the)
n homeowner/householder/!house owner | noprev=(the|nearby|a)
n building/!structure/!premises | prev=(this|historic|brick|main|old|the|existing|original|wooden) | nonext=(is|was|materials|work|works|on|and|a|from|the|regulations|has|site|code|s|permit|manager|that|')
n facility/!amenity | prev=(community|valued|local|recreational|valuable)
n instrument/device/!tool | noprev=(musical|grade|the|an|string|and) | nonext=(operated|panel|and)
n photograph/photo/picture/!image | noprev=(aerial|and|to|the|staff) | nonext=(and|of|the)
n photo/photograph/picture | noprev=(aerial|and|to|the|of)
n image/picture/photograph | noprev=(scanned|satellite|digital|the|an|and|thermal)
n record/!log/!account | prev=(written|detailed|accurate|weekly|daily|our|these|careful|complete|clear|full|their|maintenance|interview|paper|historical|keeping) | noprev=(paper|interview|historical|accurate) | nonext=(of|and|-|keeping)
n summary/!overview/!digest | prev=(quarterly|brief|short|this|a|following|monthly) | nonext=(and)
n overview/summary/!outline | noprev=an
n account/description/!report | next=of | prev=(a|detailed|brief|short|clear|the|full|vivid|written)
n explanation/!account/!description | prev=(clear|detailed|brief|this|his|her|further|full|short|possible)
n comment/remark/!observation | prev=(positive|several|the|these|her|his|their|many|some|written|public|visitor|common|frequent|this) | nonext=(on|and|cards|card|box|book)
n enthusiasm/!eagerness/!keenness/!energy | prev=(the|their|great|genuine|much|considerable|of|with|and|this|public)
n willingness/readiness/!preparedness | next=to
n ability/capacity | next=to | noprev=an
n capacity/ability | next=to
n capability/!ability/!capacity | next=(to|of)
n skill/!ability/!technique | prev=(new|practical|basic|their|these|useful|valuable|traditional|different|specific|such|social)
n expertise/knowledge/!experience | noprev=(and|the|an|with) | nonext=(and)
n knowledge/understanding/!expertise | prev=(specific|their|local|practical|detailed|basic|shared|our|specialist|good|traditional|technical) | noprev=(local|traditional) | nonext=(and|is|base|sharing)
n achievement/accomplishment/!success | noprev=(an|and)
n failure/breakdown | prev=(catastrophic|system|equipment|complete|mechanical|pump|potential|total|this|sudden|power|of) | nonext=(of|to|and)
n breakdown/failure | prev=(mechanical|equipment|frequent|pump|sudden|further|a|this|recent) | nonext=of
n danger/hazard/risk | noprev=(in|the|out|of|no) | nonext=(to|zone|of|and)
n hazard/danger/risk | noprev=(health|fire|the|biological|a) | nonext=(and|to|assessment|lights)
n threat/danger/risk | next=(to) | noprev=(the)
n disturbance/disruption/!nuisance | prev=(this|consistent|minimal|minimum|further|any|the|constant|considerable|without|unnecessary|noise|regular|significant|causing|notable) | noprev=(noise|sleep)
n disruption/disturbance/!interruption | prev=(this|minimal|minimum|further|any|the|constant|considerable|without|unnecessary|significant|causing|avoid|little|some|further|reduce|less)
n interruption/disruption | noprev=(an|and|the)
n change/alteration/!adjustment/!modification | prev=(these|minor|operational|such|proposed|small|this|several|further|structural|design|recent|other|physical|following|simple|significant|major|layout|the|two|necessary|any|key) | noprev=(this|climate|the) | nonext=(in|and|of|room|-|management|is|to)
n modification/change/alteration/!adjustment
n adjustment/change/!alteration/!modification | prev=(minor|small|operational|these|further|several|slight|necessary|some|any|seasonal)
n decision/choice/!ruling | prev=(this|responsible|the|difficult|informed|any|these|such|sensible) | nonext=(on|is|to|making|about|-|maker|was|and)
n choice/!option/!decision | prev=(good|best|sensible|sound|practical|popular|these|the) | nonext=(of|between)
n option/choice/!alternative/!possibility | prev=(best|preferred|several|two|three|these|cheaper|available|different|other|main|of|safest|possible|practical|only|funding)
n priority/!concern/!focus | prev=(main|top|first|immediate|our|key|current|this|primary) 
n focus/!emphasis/!attention | next=(on) | prev=(the|main|our|a|strong|primary|particular|this)
n emphasis/focus/!stress | next=(on) | noprev=(an)
n commitment/dedication/!devotion | prev=(their|your|the|ongoing|continued|strong|volunteers') | next=(to|of|has|and|was|[.,]) | noprev=the
n dedication/commitment/!devotion | noprev=(of|and)
n consideration/!attention/!thought | prev=(your|careful|further) | nonext=(and)
n shift/change/move | next=(from|to|in|towards|toward) | noprev=(night|day|a|evening|to|we|morning|will)
n transition/!changeover/!move | prev=(the|this|smooth|our) | next=(from|to|has|is|was|remains|will|[.,]) | noprev=the
n strain/pressure | prev=(financial|the|considerable|additional|this|increased|mechanical|significant) | noprev=(mechanical|the) | nonext=(of|and)
n foundation/basis | next=for
n basis/foundation/!footing | next=for | prev=(solid|firm|strong|good|sound|useful|a)
n baseline/!benchmark | noprev=(the|a|and) | nonext=(data|survey|measurements|and)
n framework/structure | prev=(structured|clear|the|this|formal|proper) | nonext=(for|of|and)
n farmer/grower | prev=(local|the|several|many|original|with|other|area|participating|some|for|by|of|these|neighbouring) | nonext=(market|s|'|and|markets|or)
n grower/farmer | noprev=(and)
n expert/specialist | noprev=(an|and) | nonext=(and|in|advice|opinion|on|witness)
n specialist/expert | noprev=(and|the) | nonext=(and|knowledge|equipment|team|contractor|skills|advice|contractors|training|staff|cleaning)
n instructor/teacher/!tutor | noprev=an
n teacher/!instructor/!educator | prev=(two|our|several|the|with|science|three|both|for|local|other) | noprev=(for|student)
n supervisor/manager/!overseer | noprev=(the|project|laboratory) | nonext=(dr|,)
n helper/volunteer/!assistant
n leader/!head/!organiser | prev=(group|session|walk|team|project) | noprev=project
n range/variety/!selection | next=of | prev=(wide|broad|diverse|the|this|good|whole) | noprev=(the|this|whole)
n variety/range | next=of | prev=(wide|broad|great|the|good)
n set/!collection | next=of | prev=(a|this|the|new|clear) | next=(of)
n collection/!set | next=of | prev=(a|small|large|impressive|diverse)
n majority/!bulk/!greater part | next=of | prev=(the)
n total/!sum | next=of | prev=(a|the)
n standard/!requirement | prev=(safety|modern|current|these|thermal|industry|required|recommended|relevant|minimum) | nonext=(conditions|and|of|deviation|for)
n rule/regulation/!guideline | prev=(these|safety|the|current|clear|new|operating|strict|local|parking|following|site|relevant|simple) | noprev=(golden|the|simple) | nonext=(of|for|and)
n regulation/rule/!requirement | prev=(these|safety|the|current|new|strict|local|parking|relevant|existing|council) 
n guideline/!rule | prev=(these|safety|clear|new|training|simple|basic|the|current|operating|following|written) 
n obstacle/barrier/!hurdle/!difficulty | noprev=an
n hurdle/obstacle/!barrier
n barrier/obstacle/!hurdle | next=to
v show/demonstrate/indicate/!reveal | next=(that|the|a|how|why|clear|no|some|an) | nonext=me
v demonstrate/show | next=(that|a|how|why|clear|its) | nonext=me
v indicate/show/suggest | next=that | noprev=as
v suggest/indicate/!imply | next=that | noprev=(have|has|we|i|had|resident|residents|he|she|member|members|also|who|and)
v confirm/verify | next=(that|the) | noprev=(are|and)
v verify/confirm/check | next=(the|that|all|our|each)
v explain/!point out | next=that
v note/observe/!point out/!mention | next=that | noprev=(please|be|have|should|to|is|was|been)
v observe/note/!notice/!see | next=that
v observe/see/notice/!note | next=(a|an|several|two|three|clear|some|no|many|the) | noprev=(to|and|we)
v point out/note/observe/!remark/!mention | next=that
v mention/!note/!point out/!remark | next=that
v state/say | next=that
v emphasize/stress/!underline/!underscore | next=(that|the|how)
v emphasise/stress/!underline/!underscore | next=(that|the|how)
v stress/!emphasize/!underline | next=that
v highlight/underline/!emphasize/!draw attention to | next=(the|our|how|a|that|several) | noprev=(a|the)
v underscore/underline/highlight/!emphasize | next=(the|our|how|by|in)
v reveal/show/uncover/!disclose | next=(that|a|the|several|two|some|an|no) | noprev=have
v state/declare | next=(her|his)
v report/say/state | next=that | noprev=(the|this|a|our|been|to|was|were|will|be|is)
v ask/!enquire/!inquire | next=(whether|about|if|how|why)
v inquire/ask/enquire | next=about
v ask/request | next=that | noprev=(is|to)
v propose/suggest/recommend | next=(that|a|an|the|three|two|several) | noprev=(been|is|are|was|the|have)
v recommend/suggest/!propose | next=(that|\w+ing)
v recommend/suggest/!propose | next=(a|an|the|two|three|several) | noprev=(been|is|are|was)
v agree/consent | next=to | noprev=(we|have|and|has)
v decide/!resolve/!choose/!opt | next=to
v choose/select/!pick | noprev=(to|and) | nonext=to
v select/choose/!pick | noprev=(a|the)
v begin/start/!commence | nonext=(of|the|a|with|on|by|in|at|to|from) | noprev=(the|and|monitoring)
v begin/start | next=(to|the|a|with|in|on|at|by|from) | noprev=(the|and)
v start/begin/!commence | next=(to|with|the|in|on|at) | noprev=(the|a|of|season|at|and|from)
v commence/begin/start | next=(in|on|at|with|the|immediately|[.,])
v finish/complete | next=(the|our|this|a|their) | noprev=(the|and)
v complete/finish | next=(the|our|this|a|their|by|all|on|its|in) | noprev=(been|and|be|to|the)
v conclude/finish/end | next=(on|with|at|in) | noprev=(to|be)
v continue/carry on/!go on | next=(with|\w+ing) | noprev=(and)
v continue/!proceed/!go on | next=to | noprev=(will|should|and|must|can|the|to)
v proceed/go ahead/!move forward | next=(with|as)
v remain/stay | next=(at|within|below|above|open|strictly|low|high|dry|stable|closed|constant|the|in|on) | noprev=(is|to)
v remain/!stay | next=(stable|strong|steady|low|high|open|committed|popular|pervasive|vital|important|essential|active|dependent|the|a|concerned|manageable|below)
v keep/maintain/retain/!preserve | next=(records|the|a|our|their|its) | noprev=(and|help)
v maintain/keep up | next=(this|the|our|interest|momentum|a|regular|good) | noprev=(and|to|properly|is|are)
v retain/keep/!preserve | next=(the|their|its|a|all|some|exposed)
v preserve/protect/!conserve/!safeguard | next=(the|our|this|its|their|crop|local) | noprev=(and)
v protect/safeguard/!shield/!defend | next=(the|our|this|its|their|against|residents|local|young) | noprev=(and)
v use/employ | noprev=(the|and|for|our|public|regular|land|of|their|in|workshop|water|energy|is|also|we|horn|to|still) | nonext=(of|to|,|\.)
v utilize/use/employ | noprev=and
v utilise/use/employ | noprev=and
v employ/use | next=(a|the|an|to) | noprev=people
v provide/offer/supply | next=(a|an|the|more|additional|useful|clear|basic|enough|secure|valuable|practical|some|quarterly|regular|free|professional|residents|visitors|further|shade|direct|our|broader|new|detailed|adequate|much|support|opportunities|information|safe|better|public) | noprev=(been|and|be|services|has|have|had)
v offer/provide/!give/!present | next=(a|an|the|valuable|useful|residents|visitors|practical|clear|significant|some|free|additional) | noprev=(been|and|be|the|an|to)
v supply/provide/!furnish | next=(the|a|with|all|enough|additional|by) | noprev=(the|and|water|power|of|consistent|a|to|electricity|is)
v give/offer | next=(residents|visitors|students|us|participants) | prev=(to|will|would|can|could|has|have|and|also)
v require/need | next=(a|an|careful|regular|further|additional|the|more|urgent|immediate|your|sustained|significant|repair|replacement|attention|partial|some|both|historical|two|three|only|considerable|specialist|skilled|accurate|constant) | noprev=(is|are|as|be|been|was|were|and|has|have|had)
v need/require | next=(a|an|careful|regular|further|additional|the|more|urgent|immediate|your|repair|replacement|attention|some|repairs|better|extra) | noprev=(the|no|a|this|is|are|as|be|been|was|were|and|will|we|urgent|clear)
v allow/enable/permit | next=(us|the|residents|visitors|patrons|students|local|staff|participants|for|more|them|our|users|volunteers|people) | nonext=(for|more) | noprev=(been|is|was|not|be)
v enable/allow/!permit | next=(us|the|residents|visitors|patrons|students|local|staff|participants|them|our|users|volunteers|people)
v allow for/permit/!make possible
v permit/allow | next=(us|the|residents|visitors|students|staff) | noprev=(a|the|building|parking|and)
v ensure/make sure/!guarantee | next=that
v ensure/!guarantee | next=(the|a|its|their|our|consistent|long-term|safe|continued|reliable|compliance)
v ensure/make certain/!make sure | next=(that|all|the|every|no) | nonext=(long|safe)
v improve/enhance/!boost | next=(the|water|our|safety|access|communication|public|their|its|both|visibility|efficiency|drainage|air|soil|conditions|quality|accessibility|local|community) | noprev=(and|be)
v enhance/improve/!strengthen | next=(the|our|safety|access|public|their|its|both|visibility|local|community) | noprev=(and|be)
v strengthen/!reinforce/!bolster | next=(the|our|community|this|local|their|links|ties)
v reinforce/strengthen/!support | next=(the|our|this|their|that)
v bolster/strengthen/support/!reinforce
v increase/rise/!grow | next=(from|to|by|in|slightly|sharply) | noprev=(to|an|the|this|and|be|been|modest|slight|is|further|was|significant|percent|cost|price|will|would|were|sharp|steady|temperature|numbers)
v rise/increase/!climb | next=(from|to|by|slightly|sharply|steadily) | noprev=(a|the|this|and|to)
v increase/!raise/!boost | next=(the|our|awareness|public|participation|capacity|visibility|efficiency) | noprev=(an|the|this|be|been|and|significantly)
v decrease/decline | next=(from|to|by|slightly|sharply|with|predictably|steadily|in) | noprev=(a|the|this|and|to|projected|be|been|further|was|significant|percent)
v decline/fall/decrease/!drop | next=(from|to|by|slightly|sharply|steadily) | noprev=(a|the|this|and|to|further)
v fall/drop/decline/!decrease | next=(from|to|by|slightly|sharply) | noprev=(a|the|this|and|to|of|in|will)
v drop/fall/decline/!decrease | next=(from|to|by|slightly|sharply) | noprev=(a|the|this|and|been|was|be)
v diminish/decrease/decline/!lessen | next=(to|from|with|as|over|the)
v reduce/cut/lower | next=(the|our|costs|energy|waste|noise|traffic|queue|its|their|water|by) | noprev=(and|been|be|has|have|significantly)
v reduce/cut/lower | next=by | prev=(been|be|was|were)
v lower/reduce/cut | next=(the|our|costs|energy|noise|its|their) | noprev=(and|a|is)
v minimise/!limit/!reduce/!keep down | next=(the|disruption|noise|waste|disturbance|any)
v minimize/!limit/!reduce/!keep down | next=(the|disruption|noise|waste|disturbance|any)
v limit/restrict/!confine | next=(the|vehicle|access|noise|use|our|their|public|to) | noprev=(the|a|speed|and|time|this|upper|lower|not)
v restrict/limit/!curb | next=(the|vehicle|access|noise|use|our|their|public|to)
v prevent/stop | next=(the|further|minor|any|water|damage|future|accidents|similar|contamination|flooding|litter) | noprev=(and)
v avoid/!prevent | next=(further|any|damage|delays|unnecessary|a|the|confusion|repeated)
v damage/!harm | next=(the|our|local) | noprev=(the|and|of|by|further|cause|storm|was|were|been|water|structural|be)
v harm/damage | next=(the|our|local) | noprev=(the|and|of|no)
v repair/fix/mend | next=(the|a|our|or|this|damaged|several) | noprev=(the|and|of|a|for|under|or|temporary|temporarily|major|minor|is)
v fix/repair/mend | next=(the|a|our|damaged) | noprev=(the|and|a|quick)
v replace/!swap/!renew | next=(the|old|damaged|all|worn|two|three|several) | noprev=(and|to|repair|or)
v remove/take away/!clear/!get rid of | next=(the|litter|debris|all|several|two|any|old) | noprev=(been|be|and|was|were)
v install/fit | next=(in|a|the|two|three|four|new|at|on|along|most|around|within|six|additional|internally|motion|better) | noprev=(and)
v build/construct | next=(a|the|in|by|between|an|two|three|on|of|from) | noprev=(and|confidence)
v construct/build | next=(a|the|in|by|between|an|two|three|on|using|of|from) | noprev=and
v create/!produce/!form/!generate | next=(a|an) | noprev=and
v create/!make/!draw up/!prepare | next=by | prev=(rota|plan|report|document|list|map)
v produce/generate | next=(a|an|the|more|several|results|less|substantial|electricity|two|useful|around|enough) | noprev=(and|fresh|of|local)
v generate/produce/create | next=(a|an|the|more|several|less|substantial|electricity|useful|actionable|income|considerable|noise|interest|enough) | noprev=and
v establish/set up/create | next=(a|an|the|two|three|new|clear) | noprev=(originally|and|been|be)
v set up/establish/!put in place | next=(a|an|the|two|three|new)
v develop/!devise/!draw up/!prepare/!create | next=(a|an|the|by|with|clear) | noprev=(and|to|that|we|be|also)
v design/!devise/!create/!plan | next=(by|a) | noprev=(the|and|by|of|new|original|this)
v organise/arrange | next=(a|an|by|the|for|three|two|several|regular) | noprev=(and|well)
v organize/arrange | next=(a|an|by|the|for|three|two|several|regular) | noprev=(and|well)
v arrange/organise/!plan | next=(a|an|by|the|for|three|two|several|regular) | noprev=and
v conduct/carry out/!undertake | next=(a|an|the|on|in|by|at|during|with|under|yesterday|between|regular|over|two|three|along|interviews|weekly|monthly|further|tests|from) | noprev=(and|good)
v carry out/conduct/undertake | nonext=[.,]
v undertake/carry out/conduct | noprev=and
v perform/carry out/conduct | next=(a|an|the|by|on|in|regular|basic|routine|tests|maintenance|monthly) | noprev=(and|well)
v attend/!come to/!go to | next=(the|a|our|this|by) | nonext=by | noprev=(and|to)
v take part/participate/!join in | next=in
v participate/take part/!join in | next=in
v host/!hold/!run/!put on | next=(a|an|the|two|three) | noprev=(the|our|a|and|to)
v hold/!host | next=(a|an|two|three|monthly|weekly|regular) | noprev=(and|to)
v visit/!tour | next=(the|two|three|our|a|several|each) | noprev=(the|a|our|this|to|first|and|brief|field|site|who|have|has|last|recent)
v arrive at/reach | next=(the|our|a)
v reach/arrive at/!get to | next=(the|our) | noprev=(and|to|has|have|within|not|had)
v leave/depart from/!set off from | next=(campus|school|college|the) | noprev=(on|would|will|and|the|to|which|annual|have|has|had)
v return/go back/!come back | next=to | noprev=(the|and|a|on|in|our)
v gather/collect/assemble | next=(data|information|samples|evidence|feedback|from|by|for|at|the) | noprev=(and|to|we|social|community)
v collect/gather | next=(data|information|samples|evidence|feedback|from|by|for|during|over|at|the|water|along|litter|further|more) | noprev=(and|was)
v receive/get/!obtain | next=(a|the|more|several|positive|formal|complaints|many|two|three|further|enough|requests|about) | noprev=(and|newly|be|been|well|we|had|have|has)
v obtain/get/secure/!gain | next=(a|the|more|several|formal|further|two|three|approval|funding|permission|from) | noprev=(and)
v secure/obtain | next=(funding|approval|permission|additional|further|grant) | noprev=(and|provide|safe|is|are|be|more|to|us)
v examine/inspect/study/!check | next=(the|a|each|two|three|several|\d+|our|how|by|in) | noprev=(and)
v inspect/examine | next=(the|a|each|two|three|several|our|by|for|all|every)
v check/verify/inspect | next=(the|each|all|our|every|these) | noprev=(a|the|and|to|spot|of|or)
v review/!examine/!go through | next=(the|our|all|this|each|by) | noprev=(the|a|under|our|for|this|and|internal|regular|annual|to|progress|stage|thorough)
v assess/evaluate | next=(the|whether|how|our|its|their|each|by|this|all|at)
v evaluate/assess/!judge/!appraise | noprev=(and)
v analyse/examine/study | next=(the|our|by|in|for|all|each)
v analyze/examine/study | next=(the|our|by|in|for|all|each)
v monitor/!track/!observe | next=(the|our|noise|water|air|by|progress|temperature|and|how) | noprev=(the|and|a|of)
v record/log/!document | next=(the|a|at|during|in|by|for|our|each|all|two|three|four|temperature|noise|between|any|every|on|oyster) | noprev=(the|and|of|a|no|on|percent|previous|our|for|be|frequently|complete|digital|attendance|weather)
v register/record/!reach/!show | next=(peaks|a|an|at|the|between|\d+) | noprev=(to|and|been)
v document/record/!log | next=(the|ambient|a|our|how|each|any|by|all) | noprev=(the|this|and|a|each)
v measure/!gauge/!record | next=(the|noise|water|temperature|at|soil|by|air) | noprev=(and|be|a|the|this|to|of|important|tape|safety)
v calculate/work out/!estimate/!compute | noprev=(and)
v estimate/calculate/!reckon/!judge | next=(that|the) | noprev=(an|the|and|our|cost|this)
v identify/find | next=(a|an|the|two|three|several|some|four|in|by|no|any|as) | nonext=as | noprev=(and|been|are|risk|to|be|risks)
v find/discover/!learn/!see | next=that | noprev=(will|to|and|been)
v find/discover/identify | next=(a|an|two|three|several|some|four|no|evidence|signs|in|significant) | nonext=(no|in) | noprev=(will|to|and|been|was|were|be|be)
v discover/find/!uncover | next=(that|a|an|two|three|several|some|in|the)
v detect/find/identify/!pick up | next=(a|an|the|in|two|three|no|any|at|by)
v address/tackle/!deal with | next=(the|this|these|our|each|any|by|those|both|with|several|promptly|safety|concerns) | nonext=with | noprev=(the|an|and|email|also)
v tackle/address/deal with | next=(the|this|these|our|each|any|by|those|both)
v resolve/!sort out | next=(the|this|these|any|by|within|with|in|quickly|before|remotely) | noprev=(and|been)
v solve/!resolve | next=(the|this|these|any|by) | noprev=(not)
v encounter/face/meet/!come across | next=(a|an|several|two|some|by|in|during|the|on|no)
v affect/!influence/!have an effect on/!harm | next=(the|our|local|residents|by|both|these|this|water|how|nearby|all) | nonext=(by|our) | noprev=(not|been|most|and|areas|area|were|was|also|directly|be|would|are)
v cause/!bring about/!result in/!lead to | next=(a|an|damage|delays|some|significant|serious|considerable|further|problems|disruption|localised|the) | noprev=(the|a|and|to|primary|was|main|probable|likely|been|be|or|root|were|not) | nonext=the
v lead to/result in/!bring about | next=(a|an|more|further|tangible|some|several|the|better|delays|increased|significant|serious) | nonext=the | noprev=which
v result in/lead to/!cause | noprev=(and|not)
v contribute to/add to | next=(the|our|this|a) | noprev=(willing|to)
v help/assist/!aid | next=with | noprev=(the|of|and|with|to|any)
v assist with/help with | noprev=to
v assist/help/!support/!aid | next=(with|in|us|the|residents|visitors|our|staff|local) | noprev=and | nonext=with
v encourage/!urge/!invite | next=(residents|visitors|people|members|local|the|students|families|young|more|all|participants) | noprev=(and)
v promote/encourage/!foster/!support | next=(the|local|community|safe|greater|better|public|biodiversity|healthy|sustainable|cooperation) | noprev=(and)
v foster/encourage/promote/!nurture
v express/voice/!convey | next=(concern|concerns|interest|a|their|support|our|strong|some|frustration|appreciation) | noprev=and
v raise/voice/!express | next=(concerns|concern|the|a|questions|this|several|some|objections) | nonext=(the|a|this|several|some)
v share/!pass on/!exchange | next=(the|information|their|our|knowledge|experiences|ideas|stories|findings|results) | noprev=(and|to|a|the|we|its|fair) | nonext=our
v discuss/talk about | next=(the|this|our|how|a|these|future|any|possible|their|with|matters|what) | nonext=with | noprev=(and|be|been|were|was)
v describe/!outline/!set out | next=(the|how|a|our|their|in|what|by|this) | noprev=(and|were|was|been|as)
v outline/set out/describe | next=(the|how|a|our|their|clear|in|by|this|below|several|what|key) | noprev=(and|an|the|as)
v submit/provide | next=(a|an|the|our|by|to|this|for) | noprev=(and)
v send/!forward | next=(the|a|to|our|samples|copies) | noprev=(and|to)
v prepare/draw up | next=(a|an|the|our|operating|by|this|detailed|two) | noprev=(and|been|be|is|are|was)
v write/!compose | next=(a|this) | noprev=(and|to|am)
v approve/!authorise/!endorse/!agree | next=(the|a|by|this|our|funding|an|these) | noprev=(and|has|not|been|have|yet)
v authorise/approve | next=(a|the|by|an|this)
v authorize/approve/permit/!sanction | next=(a|the|by|an|this)
v endorse/support/approve/!back | next=(the|a|by|it|this|our)
v appreciate/value/!be grateful for | next=(the|your|our|their|this|any) | noprev=and
v understand/recognise/appreciate/!realise | next=that | noprev=(to|must|it|also)
v understand/appreciate/recognise/!realise | prev=(we|i|fully) | next=(the|that|council)
v recognise/acknowledge/accept/!realise | next=(that|the)
v recognize/acknowledge/accept/!realize | next=(that|the)
v acknowledge/recognize/accept/!admit | next=(that|the)
v realise/!recognise/!see/!appreciate | next=(that|how|the)
v realize/!recognize/!see/!appreciate | next=(that|how)
v believe/think/feel | next=(that|this|the|it|these|our|we) | noprev=(to|is|are|was|be)
v expect/anticipate/!foresee | next=(that|the|a|this|these|to|further|some) | nonext=to | noprev=(is|are|was|were|been|as|be)
v anticipate/expect/!foresee | next=(that|the|a|this|these|further|some) | noprev=(as|is|are|was|were|been)
v anticipate/expect/!predict | prev=(than|originally|initially|as)
v expect/anticipate/!predict | prev=(than|originally|initially) | nonext=to
v plan/intend/!aim | next=to | noprev=(the|a|this|our|and|to|of|management|is|original)
v intend/plan/!aim/!mean | next=to | noprev=(is|are|was|were|originally)
v wish/would like/!want/!hope | next=to | prev=(we|i|also) | noprev=may
v want/wish/would like | next=to | prev=(we|i|they|who|residents|also)
v hope/!trust/!am confident | next=that | prev=(we)
v aim/!seek/!hope | next=to | noprev=(is|are|was|were|the|our|an|main|primary)
v seek/!request | next=(the|a|funding|additional|support|further|approval|permission|guidance) | noprev=(and|are|is|be)
v attempt/try | next=to | noprev=(an|the|any|first|this|our|in|no|second|and)
v try/attempt | next=to | noprev=(and|we)
v manage/run/oversee/!administer | next=(the|a|by|our|via|its|their) | nonext=via | noprev=(and|to|park|well|locally|which)
v oversee/supervise/manage/!direct | next=(the|by|our|this|all|a)
v supervise/oversee/!direct | next=(the|by|our|this|all|a) | noprev=and
v lead/!direct | next=by | noprev=(and|to)
v operate/run/!function | next=(at|on|for|from|between|as|throughout|in|two|the|with|continuously|daily|under) | nonext=(on|the|two) | noprev=(and|be|instrument|safely|to)
v operate/run | next=(the|a|two|three|by|an)
v function/work/operate | next=(as|properly|correctly|at|in|well|normally) | noprev=(a|the|this|and|social) | nonext=(in|at|as)
v contain/hold/!include/!have | next=(two|three|four|several|a|an|the|more|some|both|approximately|about|significant|\d+|over|around|evidence) | nonext=(a|an|the|more|some|both|significant|evidence) | noprev=(and|to|be)
v comprise/consist of/!be made up of | next=(a|two|three|several|the|four|an|five)
v consist of/comprise/!be made up of
v amount to/come to | noprev=(not|and)
v expend/spend | next=(approximately|about|\$|around|roughly|\d.*|the)
v spend/devote | next=(time|the|more|two|three|several|an|approximately|about) | noprev=(and|we|was|been|money|to|hours|has|have|students)
v allocate/assign/set aside/!earmark | next=(for|to|a|the|\$|funds|two|three|approximately) | nonext=to
v assign/allocate/give | next=(a|to|the|each|two) | nonext=to
v occur/happen/take place/!arise | next=(in|on|at|during|when|between|after|near|along|every|over|because|only|overnight|with|within|just|around|[.,]) | noprev=(naturally|to|and|commonly|frequently|sounds)
v happen/occur/!take place | next=(in|on|at|during|when|between|after|near|along|every|over|because|again|[.,]) | noprev=(to|and|have|what|has|what)
v take place/occur/happen | next=(in|on|at|during|between|after|along|every|over|with|[.,]) | nonext=with
v appear/seem | next=(to|that|in) | nonext=(in|that)
v seem/appear | next=(to|that|likely|unlikely|reasonable|clear|more|most|less) 
v become/!grow/!turn | next=(increasingly|more|less|apparent|clear|difficult|noticeably|warmer|colder|quieter) | nonext=(apparent|clear)
v grow/!expand/!increase | next=(from|by|steadily|rapidly|in|to) | nonext=(in|to|out) | noprev=(been|and|be|to|we)
v expand/extend/!enlarge/!broaden | next=(the|our|this|its|access|to) | nonext=to | noprev=(and|to)
v extend/!lengthen/!prolong/!expand | next=(the|our|opening|its|this) | noprev=(and|would)
v follow/!come after | prev=(then) | next=by
v follow/!observe/!comply with/!keep to | next=(the|these|all|safety) | noprev=(and|to|that|be|which|the)
v divide/split/separate | next=(into|the|by|between) | noprev=(and|we|was|were)
v combine/bring together/!merge/!unite | next=(the|with|local|a|both|our|practical|two|traditional) | nonext=with | noprev=(and)
v connect/link/!join | next=(the|to|with|with|our|two|both|residents) | nonext=(with|residents) | noprev=(and|to|be|neighbours|been)
v link/connect/!tie | next=(to|the|with|our|two) | noprev=(a|the|and|direct|clear)
v move/!shift/!transfer | next=(into|to|the|from) | nonext=(into|from) | noprev=(and|we|a|the|to|be|then|this|been)
v relocate/move/!transfer/!shift | next=(to|the|from) | noprev=and
v transfer/move/!shift | next=(to|the|from|all|into) | noprev=(the|and|a|of|data|knowledge|heat)
v place/put | next=(the|on|in|a|at|it|them|each|two|three|along|\d+|this|near|around|under) | nonext=(in|on|this|a) | noprev=(the|a|and|took|take|this|first|to|taking|in|be|taken|orders|an|been|of|any)
v place/put | next=(\d+|two|three|four|them|each|it|the) | prev=(we|he|she|then|were|was|staff|they|volunteers|team|and|cho)
v show/display/!exhibit | next=signs
v exhibit/show/display | next=(a|the|signs|some|no|clear|visible|an)
v display/show/!exhibit | next=(a|the|signs|some|on|at|in|an) | noprev=(the|and|a|small|on|public|video|of|new)
v suffer/!experience/!undergo | next=(a|from|some|significant|the|several|an|severe) | nonext=(from) | noprev=and
v deteriorate/worsen/!decline
v worsen/deteriorate | nonext=(the|our)
v exceed/!go beyond/!surpass | next=(the|our|that|this|\d+|five|its|all) | nonext=(five|\d+) | noprev=(or|and|not|to)
v achieve/reach/attain/!gain | next=(a|the|this|an|these|its|our|this|full|\d+) | noprev=(and|be)
v attain/achieve/reach
v meet/!satisfy/!fulfil/!comply with | next=(the|current|these|modern|safety|required|legal|all|our) | nonext=(our|all|the|these) | noprev=(and|we|we)
v satisfy/meet/!fulfil | next=(the|current|these|all|our)
v serve/!act/!function | next=as | noprev=(and|also|to)
v act/serve/!function | next=as | noprev=(and|the|an|will)
v answer/reply to/respond to | next=(questions|our|the) | noprev=(the|an|and|to)
v respond/reply | next=to | noprev=and | nonext=in
v tell/!inform | next=(us|me|the) | prev=(she|he|they|staff|who|also|resident|supervisor|officer|manager)
v inform/tell/!advise/!notify | next=(us|me|residents|the|visitors|staff|members) | noprev=(and|been|be|to)
v notify/inform/tell/!alert | next=(the|residents|us|all|staff|visitors|of)
v speak to/talk to/!speak with | next=(the|several|us|two|residents|local|a|staff|volunteers|one|some|about) | noprev=(we|and)
v speak/talk | next=(with|about|to) | noprev=(and|we)
v talk/speak | next=(with|about|to) | noprev=(a|the|and|short|brief|this)
v learn/!find out/!discover | next=(how|about|that|why) | noprev=(and|to|have|children)
v accumulate/build up/collect | next=(in|at|on|near|along|under|over|around|between|behind|below|beneath|during) | noprev=(and|to|has|have|had)
v lack/!be without/!have no | next=(the|a|any|adequate|sufficient|proper|basic|clear) | noprev=(a|the|and)
v act on/!respond to | next=(this|the|these)
v await/wait for | noprev=and
v wait for/await | noprev=and
v pose/present | next=(a|an|the|serious|significant|some|no)
v present/!pose | next=(a|an) | prev=(yard|site|this|which|it|that|also|condition|these|and|situation|will|would|could|may)
v represent/!constitute/!amount to | next=(a|an|approximately|about|the|around) | nonext=(the|about|approximately|around)
v verify that/confirm that/check that
v finalise/!complete | next=(the|our|a|this|and|by) | nonext=(and)
v finalize/!complete | next=(the|our|a|this|by)
v introduce/!bring in/!launch/!adopt | next=(a|the|new|in|by|an|two|three|this|several|more) | noprev=(and|be|to)
v adopt/!take up/!introduce/!follow | next=(a|the|this|an|by|new|similar|these) | noprev=(and)
v implement/put in place/introduce/!carry out | next=(the|a|by|these|this|in|new|an|several|in|as|at|two|three) | noprev=(fully|and)
v postpone/delay/!put off/!defer | noprev=(and)
v delay/postpone/!hold up/!set back | next=(the|by|until|our|further) | nonext=by | noprev=(a|the|any|and|further|this|week|without|of|been|be|to|no)
v accelerate/speed up/!hasten
v speed up/accelerate/!hasten
v facilitate/!assist/!support/!ease | next=(the|a|better|access|communication|safe|this|our)
v accommodate/!house/!hold/!fit in | next=(the|a|all|up|more|two|\d+|larger|about|around) | nonext=(up|more)
v attract/draw/!bring in/!pull in | next=(a|more|the|around|over|approximately|about|visitors|many|new|\d+|local|some|significant|both|large) | noprev=and
v draw/!attract | next=(more|visitors|large|many|people|crowds)
v decide on/choose | next=(a|the)
v clear/!tidy/!clean | next=(the|away|overgrown|debris|leaves|weeds) | nonext=(away) | noprev=(and|is|a|be|the|make|it|was|been|made)
v illustrate/show/demonstrate | next=(the|how|that|why|a|this) | noprev=and
v illustrate/!show | prev=(photographs)
v conclude/!infer/!judge/!decide | next=that
v contend/argue/maintain | next=that
v argue/contend/!maintain/!claim | next=that | noprev=(and|to)
v claim/!maintain/!assert | next=(that) | noprev=(the|and|to|a)
v specify/!state/!set out/!define | next=(the|that|by|in|a|how) | nonext=(that|by|in) | noprev=(as|and)
v investigate/look into/!examine/!explore | next=(the|this|how|whether|what|a|any|possible|these|further) | nonext=further | noprev=(and|be)
v explore/look into/!investigate/!examine | next=(the|how|whether|options|ways|possible|other|additional|further|a|this|alternative) | noprev=(and|visitors|children|then)
v deliver/!provide/!give/!present | next=(a|the|training|an|two|three|benefits) | noprev=(and|be|to)
v fail/!be unable/!not manage | next=to | prev=(have)
v benefit from/gain from/!profit from | noprev=(who|to|the)
v focus on/concentrate on/!centre on | noprev=(phase|and|the|a|main|to|be|our|strong)
v concentrate on/focus on/!centre on | noprev=and
v deal with/handle/!address/!tackle | noprev=(and|to)
v handle/deal with/!manage | next=(the|all|this|these|by) | noprev=(the|and|a) | nonext=by
v account for/make up/!represent | next=(the|approximately|about|around|roughly|nearly|\d+|most|half|more|over|almost)
v comply with/meet/!conform to/!satisfy | next=(the|current|all|safety|these|local)
v be aware/!know | next=that
x cover the cost of/meet the cost of/pay for
x cover the costs of/meet the costs of/pay for
x thank you for considering/thank you for your consideration of | next=(this|our|the)
v resolve/!deal with/fix | next=(within|remotely|quickly|before)
x old/existing/aging | next=(equipment|pipes|pump|system|boiler|machinery|wiring)
"""
FAM = [(a, b.split("/")) for a, b in (x.split(" ", 1) for x in """v remain/stay
v begin/start
v require/need
x now/currently
n phase/stage
v perform/carry out/conduct
x while/whereas/although
x brief/short
v install/fit
x minor/small/slight/modest
n task/job
x during/over the course of
v ensure/guarantee
x regarding/concerning/about
x near/close to
x despite/in spite of
x critical/crucial/vital
v generate/produce/create
v verify/confirm/check
v identify/find
v permit/allow
x multiple/several/various
x annual/yearly
n problem/issue/difficulty
x after/following
v underscore/underline/highlight/emphasize
n concern/worry
x primary/main/principal
v inspect/examine
x however/nevertheless/nonetheless
v build/construct
n failure/breakdown
v utilize/use/employ
x located/situated/positioned
v finish/complete
v observe/note/notice/see
x often/frequently/regularly
v raise/voice/express
v reveal/show/uncover/disclose
n damage/harm
x larger/bigger
x designed to/intended to/meant to
v want/wish/would like
x promising/encouraging/positive
x on track/on schedule/on course
v collect/gather
x called/known as/named
x old/ageing
x consistent/steady
v reduce/cut/lower
x largest/biggest
n farmer/grower
x nearly/almost/virtually
v happen/occur/take place
n support/assistance
v assign/allocate/give
v organise/arrange
v resolve/sort out
v relocate/move/transfer/shift
n purpose/aim/objective
v offer/provide/present
x fully/completely/entirely
x prepared/ready/willing
x confident/certain/sure
n evidence/signs/indications
v assess/evaluate
v rise/increase/climb
n reduction/decrease
v decline/fall/drop
n disruption/disturbance/interruption
x nearby/neighbouring/surrounding
x greatly/considerably/significantly/very much
v maintain/keep up
n instructor/teacher/tutor
n dwelling/home/house/property
x complex/complicated
x major/significant/substantial
x grateful/thankful/appreciative
n variety/type
x formal/official
x further/additional
n opportunity/chance
v discuss/talk about
x particularly/especially/notably
x furthermore/moreover/additionally/in addition
x simply/merely/just/only
x keen/eager
x each/every
n discussion/conversation/talk
x regular/frequent/routine
v exceed/go beyond/surpass
x preliminary/initial/early
v propose/suggest/recommend
v operate/run
v appear/seem
x due to/owing to/because of/as a result of
x in conclusion/to conclude/in summary
v conclude/end
x whether/if
v seek/hope
v place/put
v tell/inform
n role/part
v prevent/stop
v expend/spend
n visit/trip
n spirit/sense
x many/numerous
x broader/wider
n visitor/guest
n symptom/sign/indication
x broad/wide
x noisy/loud
n fee/charge
n rubbish/litter/waste
n street/road
v serve/act/function
n help/aid
n location/site
n pattern/trend
v await/wait for
v improve/enhance/boost
v attend/come to/go to
v attain/achieve/reach
v attempt/try
v lead/direct
v believe/think/feel
v link/connect/tie
x beyond/outside
n guideline/rule
v hold/host
n delay/hold-up/setback
x likely/probably
x safely/securely
x urgent/pressing
x correct/right/proper
v retain/keep/preserve
n shop/store
x quite/fairly/rather
v ask/enquire/inquire
n summary/overview/digest
x happy/glad/pleased
n danger/hazard/risk
v choose/select/pick
v replace/swap/renew
n reason/cause
n absence/lack
v send/forward
v draw/attract
n benefit/advantage/gain
n mistake/error
n impact/effect
n area/zone/section
n defect/fault/flaw
x large/sizeable
x necessary/needed/required
n method/approach/technique
v expect/anticipate/foresee
n portion/stretch
n strain/pressure
v diminish/lessen
x impressed/struck
x expensive/costly
x still/yet
v state/say
x useful/helpful/valuable
v decide/opt
x extra/added
n decision/choice/ruling
v supply/furnish
v notify/alert
x because/since
x among/amongst
x older/elderly
x hot/very warm
x cooler/colder
v respond/reply
x accurate/precise/reliable
n finding/result
x stable/constant
x subsequent/later
x precisely/exactly
v review/go through
x beside/next to/alongside
v describe/outline/set out
n obstacle/barrier/hurdle
x informal/casual/unofficial
x unsafe/dangerous/hazardous
v lead to/result in/bring about
x quiet/calm/peaceful
n total/sum
n baseline/benchmark
v deteriorate/worsen
n garden/plot
n car/vehicle
x not only/not just
x gradual/slow
n skill/ability
v agree/consent
v approve/authorise/endorse
v be aware/know
v prepare/draw up
x totally/wholly
x clear/distinct
x toward/towards
v develop/devise
x very/extremely/highly
x key/important/central
v address/tackle/deal with
x entire/whole/full
n comment/remark/observation
v strengthen/reinforce/bolster
x sustained/continued
x dedicated/committed
v satisfy/meet/fulfil
x overly/too/excessively
n field trip/field visit/site visit
v focus on/concentrate on/centre on
x potential/possible
x on time/as planned
x noticeable/marked
n effort/endeavour
n timetable/schedule/timeline
n event/gathering
x common/typical
v judge/appraise
x higher/greater/increased
x heavy/intense
x recently/newly/lately
n emphasis/focus/stress
n leader/head/organiser
v encourage/urge/invite
v foster/promote/nurture
v claim/assert
x largely/mainly/mostly/chiefly
x realistic/sensible/reasonable
x fair/acceptable
v proceed/go ahead/move forward
x instead of/rather than/in place of
v protect/conserve/safeguard
v shield/defend
x aware/conscious/mindful
x type of/kind of/sort of
x accurately/correctly
x severe/serious/acute
x potentially/possibly
x perhaps/maybe
x simple/straightforward/basic
v estimate/calculate/reckon
x consistently/steadily/reliably
x cherished/treasured/much-loved
x rapid/quick/swift/fast
n aspect/element/feature
v explain/point out
n funds/money/funding
v restrict/limit/curb
x previously/formerly/earlier
x current/existing
x defective/faulty
x damaged/broken
x harmful/damaging
x voluntary/unpaid
n pavement/footway
v establish/set up
v bring in/pull in
x previous/prior/preceding
n examination/inspection
n accumulation/build-up/buildup
v specify/define
x adjacent to/bordering
v assist with/help with
v divide/split/separate
x most of/the majority of/much of
x wonderful/marvellous/delightful
v secure/obtain
v receive/get
v share/pass on
v write/compose
v contend/argue
x at present/presently
n advice/guidance/counsel
n member of staff/staff member/employee
x therefore/thus/consequently/accordingly
x clearly/plainly/evidently
x thorough/careful/detailed
x solely/exclusively/purely
v fail/be unable/not manage
x closely/carefully
x numerical/numeric
n expert/specialist
v set aside/earmark
v act on/respond to
v answer/reply to
x at least/no fewer than
x interesting/intriguing
v introduce/launch/adopt
v take up/follow
x widespread/usual
n incident/episode
n foundation/basis
x according to/based on
x before/prior to/ahead of
x overall/general
x in short/in sum
x to date/so far/thus far/up to now
v comprise/consist of/be made up of
n standard/requirement
x types of/kinds of/sorts of
x again/once more/once again
x suspected/thought/believed
n majority/bulk/greater part
v accelerate/speed up/hasten
n example/instance/case
n responsibility/duty
x final/closing
n expertise/knowledge/experience
v suffer/undergo
v leave/depart from/set off from
x permanent/lasting/fixed
x hands-on/practical
v be without/have no
x at the same time/meanwhile/equally
x remarkably/surprisingly/strikingly
x gradually/slowly/bit by bit
x whenever/each time/any time
x across/throughout
n response/reaction
v repair/fix/mend
v postpone/put off/defer
v arrive at/get to
x at this stage/at this point/for now
x strong/robust/solid/firm
x able to/in a position to
n photo/photograph/picture
v return/go back/come back
n atmosphere/mood
n range/selection
x sufficient/enough/adequate
x approximately/around/roughly
x in need of/requiring/needing
x per month/a month/each month
x enjoyable/pleasant/agreeable
v realise/recognise/appreciate
v realize/recognize
v acknowledge/accept/admit
n improvement/enhancement
n agreement/understanding
n colleague/co-worker
v record/log/document
x enduring/long-term
n measure/step/precaution
v learn/find out/discover
x provisionally/tentatively
x opposite/facing/across from
x directly/straight/in person
x qualified/trained/competent
n feedback/comments/responses
n expenditure/spending/outlay
v speak to/talk to/speak with
x annually/each year/every year
x per year/a year
x together/jointly/collectively
v take part/participate/join in
x provisional/tentative
x reduced/decreased
n period/spell
x with care/thoroughly
x in detail/at length/in depth
x suitable/appropriate
n attendee/participant
v contribute to/add to
x visible/apparent
x immediate/prompt
v work out/compute
v hold up/set back
n amount/quantity/volume
x generally/usually/typically/normally
x per day/a day/each day/daily
x available/on hand/accessible
x impressive/striking/remarkable
x in place/in operation/in force
n commitment/dedication/devotion
n capability/capacity
x obvious/evident
x as expected/as anticipated/as predicted
x for the past/for the last/over the past
x over the last/during the past/in the past
x ongoing/continuing
v accommodate/fit in
x along with/together with/as well as
x more than/over
x primarily/principally
x so that/in order that
x with regard to/as for
x reasonably/relatively
x unlikely/not expected
x beforehand/in advance
x challenging/difficult/demanding
x hard/tricky
x unfortunately/regrettably/sadly
n explanation/account/description
x originally/initially/at first
v expand/extend/enlarge/broaden
v lengthen/prolong
v investigate/look into/explore
v account for/make up/represent
x for example/for instance
x upcoming/forthcoming/coming
v supervise/oversee
x feasible/practicable
x quickly/rapidly/swiftly/speedily
x severely/badly/seriously/heavily
x a variety of/a range of/a mix of
x except for/apart from/other than
n option/alternative/possibility
x experienced/seasoned/skilled
n plan/proposal/scheme
n suggestion/recommendation/idea
x substantially/markedly
x sharply/steeply/abruptly
x noticeably/distinctly/visibly
x fewer than/under/below
n instrument/device/tool
x aimed at/directed at/intended for
n drawback/disadvantage/shortcoming
x cover the cost of/meet the cost of/pay for
v authorize/sanction
v trust/am confident
x sometimes/occasionally/at times
n expansion/enlargement/extension
n difference/contrast/distinction
n fluctuation/variation/swing
n path/footpath/track/walkway
n building/structure/premises
n supervisor/manager/overseer
v continue/go on
x subsequently/afterwards
x interestingly/curiously
x possible to/feasible to
n task list/list of tasks
v allow for/make possible
n factor/consideration
v constitute/amount to
v manage/administer
x similarly/likewise/in the same way
x insufficient/inadequate/not enough
x poor/deficient
x due to be/expected to be/set to be
n willingness/readiness/preparedness
v combine/bring together/merge/unite
v benefit from/gain from/profit from
x in addition to/besides/on top of
x identical/exactly alike/the same
n surroundings/environment/setting
x consistent with/in line with/in keeping with
v implement/put in place
n establishment/creation/setting up
n homeowner/householder/house owner
x surprising/unexpected
x unforeseen/unanticipated/surprise
v value/be grateful for
x inexpensive/low-cost/affordable
n enthusiasm/eagerness/keenness/energy
v become/grow/turn
n meeting/session
n change/alteration/adjustment/modification
x essential/indispensable
x invaluable/extremely useful/extremely valuable
n achievement/accomplishment/success
x numerous other/many other
x roughly equal/about equal
x per week/a week/each week/weekly
x slightly/marginally/somewhat/a little
x finally/eventually/ultimately/at last
x in time/in the end
x lastly/last of all/to finish
x extensive/wide-ranging
x today/nowadays
n set/collection
v detect/pick up
x fortunately/thankfully/happily/luckily
x unsatisfactory/substandard
x in the event of/in case of
n procedure/process/practice
n facility/amenity
n price/cost
v tidy/clean
x unable to/not able to/in no position to
x inaccessible/out of reach/hard to reach
x beneath/underneath
n cooperation/collaboration/teamwork
v facilitate/assist/ease
x entirely new/completely new
x in response to/in answer to
n staff members/members of staff/employees
x specifically/expressly
x unique/distinctive/special/singular
x responsible for/in charge of
x in contrast/by contrast/conversely/on the other hand
x most likely/very likely/in all likelihood
x importantly/crucially
n transition/changeover
n assessment/evaluation/appraisal
x immediately/promptly/at once/straight away
x excellent/very good/outstanding/first-rate
x during the last/in the last
x notable/noteworthy
n conclusion/judgement
v verify that/confirm that/check that
x dependable/trustworthy
n projection/calculation
x considerable/appreciable
v display/exhibit
x temporary/interim/short-term/stopgap
v accumulate/build up
x urgently/as a matter of urgency/without delay
x at the end of/at the close of
x caused by/attributable to
v affect/influence/have an effect on
n helper/volunteer/assistant
x though/even though
v minimise/keep down
v remove/take away/get rid of
x modern/up-to-date/contemporary
x young people/youngsters/younger people/the young
v comply with/keep to
x a wide range of/a broad range of/a wide variety of
x at the beginning of/at the start of
x previously unknown/hitherto unknown
v make certain/make sure
x various types of/several kinds of/different kinds of
x cover the costs of/meet the costs of
x in the coming/over the coming/during the coming
x over the next/in the next/during the next
n consequence/implication
x scheduled to/expected to/set to
x such as/including/among them
x local/neighbourhood
n partnership/joint work
v illustrate/demonstrate
x continuous/continual
v intend/mean
x as soon as possible/at the earliest opportunity
v encounter/face/come across
x thank you for considering/thank you for your consideration of""".split("\n"))]
NCARD = 99

_S = {}
def _setup():
    if not _S: _S['t'] = compile_lex(LEX); _S['c'] = contexts(LEX)
    return _S

def embed(text, key, bits):
    s = _setup(); text = norm(text)
    c = Coder(FAM, NCARD, key, s['c'], K)
    global LAM
    sites = find_sites(text, s['t']); out = text
    for LAM in (0.5, 0.2, 0.05):
        out = c.embed(text, sites, bits, 2 if LAM == 0.5 else 3)[0]
        if c.read(out) == bits: break
    return out + "\n"

def read(text, key):
    s = _setup()
    return Coder(FAM, NCARD, key, s['c'], K).read(norm(text))
