"""Keyed text watermark for plain ASCII English documents.

Carrier idea: a document contains many small, grammatically optional binary
choices (serial comma present/absent, comma before "but", comma after a
fronted date phrase or connective, hyphen in "re-open"/"six-week",
"percent" vs "%", "a.m." vs "am", ordinal suffix on a date, British vs
American spelling, towards/toward ...).  Each is a "site" with two natural
states (0 = plain form, 1 = marked form).  The key decides, for every site
in document order within its family, which payload bit it carries and how
states map to 0/1.  embed() rewrites each site into its required state
(normally a one-character edit); read() re-detects sites from the possibly
damaged text and recovers the payload by maximum likelihood over all 2^K
bit strings, aligning every carrier family with a small dynamic program so
that sites destroyed or duplicated by word deletion, synonym substitution
or paragraph re-flow are tolerated.  Punctuation-like states survive those
channels, so only a full paraphrase loses the payload.

Deterministic, standard library only, no network.
"""

import hashlib
import re
import unicodedata

K = 6
_D = 6
_MAX_HYP = 1 << K

_MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2013: "-",
        0x2014: "-", 0x2012: "-", 0x2015: "-", 0x2010: "-", 0x2011: "-",
        0x2212: "-", 0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " "}


def _norm(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").translate(_MAP)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if c == "\n" or 32 <= ord(c) < 127 or c == "\t")
    text = text.replace("\t", " ")
    paras = []
    for block in re.split(r"\n[ ]*\n", text):
        block = re.sub(r"[ \t]+", " ", block).strip()
        if block:
            paras.append(block)
    return "\n\n".join(paras) + "\n"


def _h(key, *parts):
    h = hashlib.sha256()
    h.update(str(key).encode())
    for p in parts:
        h.update(b"|")
        h.update(str(p).encode())
    return int.from_bytes(h.digest(), "big")


# ------------------------------------------------------------------ lexicons

_STOP = set("""a an the this that these those it its in on at by for from with of to
and or but as if when while after before during since until we i he she they you
our your his her their my its there here what which who whom how why not no nor
so too very can will may might must shall should would could do does did done
is are was were be been being am has have had having all any each every some
many most both none into onto upon about over under again further once also
than then because against between through above below up down out off only own
same such per like unlike mid plus via amid amongst towards toward whilst among
amidst near of off unto till since for with""".split())

_AUX = set("is are was were be been being has have had having will would shall "
           "should can could may might must do does did remain remains remained "
           "stay stays stayed".split())

_PREP = ("In|On|At|By|After|Before|During|Since|Until|For|From|As|Despite|With|"
         "Following|Amid|Throughout|Between|Over|Under|Across|Against|Beyond|"
         "Around|Near|Upon|Without|Within|Toward|Towards")
_CONN = ("Thus|Hence|Then|Also|Now|First|Second|Third|Finally|Overall|Instead|"
         "Otherwise|Together|Similarly|Next|Still|Yet|Later|Meanwhile")
_MONTHS = ("January|February|March|April|May|June|July|August|September|October|"
           "November|December")
_DAYS = "Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday"
_DATE_TOK = r"(?:%s|%s|\d{1,2}(?:st|nd|rd|th)|\d{4})" % (_MONTHS, _DAYS)
_DATE_TOK2 = r"(?:%s|%s|\d{1,2}(?:st|nd|rd|th)|\d{4}|\d{1,2})" % (_MONTHS, _DAYS)
_DATE_SEQ = r"%s(?:\s+%s){0,2}" % (_DATE_TOK, _DATE_TOK2)

_F2_BAD = set("all anything everything nothing anyone nobody none".split())
_F1_NUM = set("hundred thousand million billion".split())
_UNITS = set("page pages meter meters metre metres mile miles kilometer "
             "kilometers hour hours minute minutes day days week weeks month "
             "months year years ton tons item items member members unit units "
             "person people degree degrees block blocks story stories "
             "room rooms word words line lines cent cents pound pounds dollar "
             "dollars".split())
_NUMWORDS = set("one two three four five six seven eight nine ten eleven twelve "
                "thirteen fourteen fifteen sixteen seventeen eighteen nineteen "
                "twenty thirty forty fifty sixty seventy eighty ninety hundred"
                .split())
_PREFIXES = ("re|co|non|pre|post|sub|semi|anti|counter|super|multi|ultra|extra|"
             "inter|intra|trans|micro|macro|pseudo|quasi|self|cross|well")
_W1 = set("long short low high wide deep full half north south east west mid "
          "night day week month year term cost time world city double single "
          "hand two three four five six seven eight nine ten eleven twelve "
          "thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty "
          "thirty forty fifty sixty seventy eighty ninety hundred".split())
_W2 = set("week weeks weekend month months year years day days hour hours "
          "minute minutes term terms cost costs saving savings time times "
          "light lights frequency pitched member members block blocks lift "
          "clean being received known sized old new long short high low end "
          "run span period session course income level".split())
_NEXT_STOP = set("""is are was were be been being has have had will would can
could should must may might do does did and or but of to in on at for with as
by from into than then that which who when while if because so too also not no
a an the its their our your his her this these those there here very been"""
                 .split())
_ING_OK = set("cost time term week month year day hour minute frequency income "
              "level end".split())


def _words(s):
    return re.findall(r"[A-Za-z0-9']+", s)


class _Site:
    __slots__ = ("start", "end", "state", "a", "b", "rep")

    def __init__(self, start, end, state, a, b, rep):
        self.start, self.end, self.state = start, end, state
        self.a, self.b, self.rep = a, b, rep


def _merge(sites):
    sites.sort(key=lambda s: (s.start, -s.end, s.state))
    out = []
    for s in sites:
        if out and s.start < out[-1].end:
            continue
        out.append(s)
    return out


_ANCHOR = r"(?:^|[.!?]\s+|\n)\s*"

# ------------------------------------------------------------- f1: serial comma

def _f1(t):
    out = []
    for m in re.finditer(r",\s*(?:,\s*)?(and|or)\b", t):
        after = t[m.end():]
        seg = re.split(r"[.,;:!?]", after)[0]
        fw = _words(seg)
        if len(fw) < 1 or len(fw) > 3:
            continue
        if any(w[0].isupper() for w in fw):
            continue
        if any(w.lower() in _F1_NUM for w in fw):
            continue
        a3 = _words(after)[:3]
        if any(w.lower() in _AUX or w.lower().endswith("ed") for w in a3):
            continue
        if (a3 and a3[0].lower().endswith("s") and not a3[0].lower().endswith("ss")
                and len(a3) >= 3
                and all(w[0].islower() and w.lower() not in _STOP for w in a3[1:])):
            continue
        pre = t[:m.start()].rstrip()
        tail = pre.split(" ")[-1] if pre else ""
        tw = _words(tail)
        if not tw or len(tw) > 2 or any(w[0].isupper() for w in tw):
            continue
        if any(w.lower() in _F1_NUM for w in tw):
            continue
        out.append(_Site(m.start(), m.end(), 1, m.start(), m.start() + 1, ""))
    for m in re.finditer(r",\s+([^,\n]{1,26}?)\s+(and|or)\b", t):
        tw = _words(m.group(1))
        if not tw or len(tw) > 2 or any(w[0].isupper() for w in tw):
            continue
        if any(w.lower() in _F1_NUM for w in tw):
            continue
        after = t[m.end():]
        seg = re.split(r"[.,;:!?]", after)[0]
        fw = _words(seg)
        if len(fw) < 1 or len(fw) > 3:
            continue
        if any(w[0].isupper() for w in fw):
            continue
        if any(w.lower() in _F1_NUM for w in fw):
            continue
        a3 = _words(after)[:3]
        if any(w.lower() in _AUX or w.lower().endswith("ed") for w in a3):
            continue
        if (a3 and a3[0].lower().endswith("s") and not a3[0].lower().endswith("ss")
                and len(a3) >= 3
                and all(w[0].islower() and w.lower() not in _STOP for w in a3[1:])):
            continue
        cj = m.start(2)
        out.append(_Site(m.start(), m.end(), 0, cj - 1, cj - 1, ","))
    return _merge(out)


# ------------------------------------------------------- f2: comma before "but"

def _but_clause_ok(t, bp):
    seg = t[:bp]
    cut = max(seg.rfind("."), seg.rfind("!"), seg.rfind("?"), seg.rfind("\n"))
    return len(_words(seg[cut + 1:])) <= 14


def _f2(t):
    out = []
    for m in re.finditer(r",\s+(but)\b", t):
        bp = m.start(1)
        if not _but_clause_ok(t, bp):
            continue
        bw = _words(t[max(0, bp - 16):bp])
        if bw and bw[-1].lower() in _F2_BAD:
            continue
        c = m.start()
        out.append(_Site(m.start(), m.end(), 1, c, c + 1, ""))
    for m in re.finditer(r"[a-z]\s+(but)\s+[a-z]", t):
        bp = m.start(1)
        if not _but_clause_ok(t, bp):
            continue
        bw = _words(t[max(0, bp - 16):bp])
        if bw and bw[-1].lower() in _F2_BAD:
            continue
        out.append(_Site(m.start(), m.end(), 0, bp - 1, bp - 1, ","))
    return _merge(out)


# --------------------------------------------- f3: comma after fronted date/conn

def _f3(t):
    out = []
    for m in re.finditer(_ANCHOR + r"(%s)\s+(%s)(,)\s*(?=[a-z0-9\"'])" % (_PREP, _DATE_SEQ), t):
        c = m.start(3)
        out.append(_Site(m.start(), m.end(), 1, c, c + 1, ""))
    for m in re.finditer(_ANCHOR + r"(%s)\s+(%s)(\s+)(?=[a-z0-9])" % (_PREP, _DATE_SEQ), t):
        w = m.start(3)
        out.append(_Site(m.start(), m.end(), 0, w, w, ","))
    return _merge(out)


def _f11(t):
    out = []
    for m in re.finditer(_ANCHOR + r"((?:%s))(,)(\s+)" % _CONN, t):
        c = m.start(2)
        out.append(_Site(m.start(), m.end(), 1, c, c + 1, ""))
    for m in re.finditer(_ANCHOR + r"((?:%s))(\s+)(?=[a-z])" % _CONN, t):
        w = m.start(2)
        out.append(_Site(m.start(), m.end(), 0, w, w, ","))
    return _merge(out)


# ------------------------------------------------------------ f4: prefix hyphen

def _f4(t):
    out = []
    for m in re.finditer(r"(?<![A-Za-z-])(%s)(?![A-Za-z])" % _PREFIXES, t):
        p = m.end()
        if t[p:p + 1] == "-":
            m2 = re.match(r"([a-z]{3,})(?![A-Za-z-])", t[p + 1:])
            if m2 and m2.group(1) not in _STOP:
                w2 = m2.group(1)
                out.append(_Site(m.start(), p + 1 + len(w2), 1, p, p + 1, " "))
        elif t[p:p + 1] == " ":
            m2 = re.match(r"([a-z]{3,})(?![A-Za-z])", t[p + 1:])
            if m2:
                w2 = m2.group(1)
                if w2 not in _STOP and not re.match(r"\s*-[-\w]", t[p + 1 + len(w2):]):
                    out.append(_Site(m.start(), p + 1 + len(w2), 0, p, p + 1, "-"))
    return _merge(out)


# ------------------------------------------------- f30: compound modifier hyphen

def _f30(t):
    w1pat = "|".join(sorted(_W1))
    out = []
    for m in re.finditer(r"(?<![A-Za-z-])(%s)(?![A-Za-z])" % w1pat, t):
        w1 = m.group(1)
        p = m.end()
        if t[p:p + 1] == "-":
            m2 = re.match(r"([a-z]{2,})(?![A-Za-z-])", t[p + 1:])
            if m2 and m2.group(1) in _W2:
                w2 = m2.group(1)
                if _f30_ok(t, p + 1 + len(w2), w1, w2):
                    out.append(_Site(m.start(), p + 1 + len(w2), 1, p, p + 1, " "))
        elif t[p:p + 1] == " ":
            m2 = re.match(r"([a-z]{2,})(?![A-Za-z])", t[p + 1:])
            if m2 and m2.group(1) in _W2:
                w2 = m2.group(1)
                nxt = t[p + 1 + len(w2):]
                if not re.match(r"\s*-[-\w]", nxt) and _f30_ok(t, p + 1 + len(w2), w1, w2):
                    out.append(_Site(m.start(), p + 1 + len(w2), 0, p, p + 1, "-"))
    return _merge(out)


def _f30_ok(t, after_w2, w1, w2):
    rest = t[after_w2:]
    nw = re.match(r"\s*([A-Za-z]+)", rest)
    if w1 in _NUMWORDS or w2 in _NUMWORDS:
        if w2 not in _UNITS or w2.endswith("s"):
            return False
        if not nw:
            return False
        word = nw.group(1)
        if word[0].isupper() or word.lower() in _NEXT_STOP:
            return False
        if word.lower().endswith("ed"):
            return False
        if word.lower().endswith("ing") and w2 not in _ING_OK:
            return False
        return True
    if not nw:
        return True
    word = nw.group(1)
    if word[0].isupper():
        return False
    if word.lower() in _NEXT_STOP or word.lower().endswith("ed"):
        return False
    if word.lower().endswith("ing") and w2 not in _ING_OK:
        return False
    return True


# ------------------------------------------------------------------ f5: percent

def _f5(t):
    out = []
    for m in re.finditer(r"\b(\d[\d,.]*)\s*%(?![A-Za-z0-9])", t):
        out.append(_Site(m.start(), m.end(), 1, m.start(), m.end(),
                         m.group(1) + " percent"))
    for m in re.finditer(r"\b(\d[\d,.]*)\s+percent\b", t):
        out.append(_Site(m.start(), m.end(), 0, m.start(), m.end(), m.group(1) + "%"))
    return _merge(out)


# -------------------------------------------------------------- f7: a.m. vs am

def _f7(t):
    out = []
    for m in re.finditer(r"\b(\d{1,2}:\d{2})\s*((?:[ap]\.m\.)|(?:[AP]\.M\.))", t):
        if t[m.end():m.end() + 1] in ".,;:!?":
            continue
        g = m.group(2)
        suf = ("am" if g[0] in "aA" else "pm")
        if g[0].isupper():
            suf = suf.upper()
        out.append(_Site(m.start(), m.end(), 1, m.start(), m.end(),
                         "%s %s" % (m.group(1), suf)))
    for m in re.finditer(r"\b(\d{1,2}:\d{2})\s*((?:[ap]m)|(?:[AP]M))\b", t):
        if t[m.end():m.end() + 1] in ".,;:!?":
            continue
        g = m.group(2)
        dot = g[0] + "." + g[1] + "."
        out.append(_Site(m.start(), m.end(), 0, m.start(), m.end(),
                         "%s %s" % (m.group(1), dot)))
    return _merge(out)


# --------------------------------------------------------------- f14: as well

def _f14(t):
    out = []
    for m in re.finditer(r",\s+as well(?=\s*[.!?])", t):
        out.append(_Site(m.start(), m.end(), 1, m.start(), m.start() + 1, ""))
    for m in re.finditer(r"(?<=[a-z0-9)])\s+as well(?=\s*[.!?])", t):
        out.append(_Site(m.start(), m.end(), 0, m.start(), m.start(), ","))
    return _merge(out)


# ------------------------------------------------------- f18: towards/toward...

def _f18(t):
    table = {"towards": "toward", "toward": "towards", "amongst": "among",
             "among": "amongst", "amidst": "amid", "amid": "amidst",
             "whilst": "while", "while": "whilst"}
    long1 = {"towards", "amongst", "amidst", "whilst"}
    out = []
    for m in re.finditer(r"\b(towards|amongst|amidst|whilst|toward|among|amid|while)\b", t):
        out.append(_Site(m.start(), m.end(), 1 if m.group(0) in long1 else 0,
                         m.start(), m.end(), table[m.group(0)]))
    return _merge(out)


# ------------------------------------------------------------ f19: UK/US forms

_PAIRS = [
    ("programmes", "programs"), ("programme", "program"),
    ("catalogues", "catalogs"), ("catalogue", "catalog"),
    ("judgement", "judgment"), ("travelled", "traveled"),
    ("travelling", "traveling"), ("cancelled", "canceled"),
    ("cancelling", "canceling"), ("modelled", "modeled"),
    ("modelling", "modeling"), ("labelled", "labeled"),
    ("labelling", "labeling"), ("fuelled", "fueled"),
    ("fuelling", "fueling"), ("signalled", "signaled"),
    ("marvellous", "marvelous"), ("neighbours", "neighbors"),
    ("neighbour", "neighbor"), ("neighbourhoods", "neighborhoods"),
    ("neighbourhood", "neighborhood"), ("labour", "labor"),
    ("labours", "labors"), ("favour", "favor"), ("favours", "favors"),
    ("colour", "color"), ("colours", "colors"), ("honour", "honor"),
    ("behaviour", "behavior"), ("behaviours", "behaviors"),
    ("humour", "humor"), ("rumour", "rumor"), ("defence", "defense"),
    ("offence", "offense"), ("licence", "license"),
    ("centre", "center"), ("centres", "centers"),
    ("metre", "meter"), ("metres", "meters"), ("theatre", "theater"),
    ("litre", "liter"), ("litres", "liters"), ("fibre", "fiber"),
    ("grey", "gray"), ("enrolment", "enrollment"),
    ("instalment", "installment"), ("fulfil", "fulfill"),
    ("skilful", "skillful"), ("counsellor", "counselor"),
    ("traveller", "traveler"), ("travellers", "travelers"),
    ("jewellery", "jewelry"),
    ("organisations", "organizations"), ("organisation", "organization"),
    ("organise", "organize"), ("organised", "organized"),
    ("organising", "organizing"), ("recognised", "recognized"),
    ("recognise", "recognize"), ("realised", "realized"),
    ("realise", "realize"), ("specialised", "specialized"),
    ("analyse", "analyze"), ("analysed", "analyzed"),
    ("emphasise", "emphasize"), ("summarise", "summarize"),
    ("utilise", "utilize"), ("utilised", "utilized"),
    ("prioritise", "prioritize"),
]
_UK = dict(_PAIRS)
_US = {v: k for k, v in _PAIRS}
_f19pat = re.compile(r"(?<![A-Za-z-])(%s)(?![A-Za-z-])" %
                     "|".join(sorted(list(_UK) + list(_US), key=len, reverse=True)))


def _f19(t):
    out = []
    for m in _f19pat.finditer(t):
        w = m.group(1)
        if w[0].isupper():
            continue
        if w in _UK:
            out.append(_Site(m.start(), m.end(), 1, m.start(), m.end(), _UK[w]))
        elif w in _US:
            out.append(_Site(m.start(), m.end(), 0, m.start(), m.end(), _US[w]))
    return _merge(out)


# ------------------------------------------------------- f28: date ordinal suffix

def _f28(t):
    out = []
    for m in re.finditer(r"\b((?:%s))\s+(\d{1,2})(st|nd|rd|th)\b" % _MONTHS, t):
        out.append(_Site(m.start(), m.end(), 1, m.start(3), m.end(3), ""))
    for m in re.finditer(r"\b((?:%s))\s+(\d{1,2})\b(?![sntk]\w|\d)" % _MONTHS, t):
        n = int(m.group(2))
        suf = "th"
        if n % 100 not in (11, 12, 13):
            suf = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
        out.append(_Site(m.start(), m.end(), 0, m.end(2), m.end(2), suf))
    return _merge(out)


# ------------------------------------------------- f46: thousands separators

def _group(nstr):
    s = nstr
    out = []
    while len(s) > 3:
        out.insert(0, s[-3:])
        s = s[:-3]
    out.insert(0, s)
    return ",".join(out)


def _f46(t):
    out = []
    for m in re.finditer(r"\b(\d{1,3}(?:,\d{3})+)\b", t):
        val = int(m.group(1).replace(",", ""))
        if val < 10000:
            continue
        out.append(_Site(m.start(), m.end(), 1, m.start(), m.end(), str(val)))
    for m in re.finditer(r"\b(\d{5,})\b", t):
        val = int(m.group(1))
        if val < 10000:
            continue
        out.append(_Site(m.start(), m.end(), 0, m.start(), m.end(), _group(m.group(1))))
    return _merge(out)


FAMILIES = [_f1, _f2, _f3, _f11, _f4, _f30, _f5, _f7, _f14, _f18, _f19, _f28, _f46]


def _all_sites(t):
    out = []
    for f in FAMILIES:
        try:
            out.append(f(t))
        except Exception:
            out.append([])
    return out


# ---------------------------------------------------------------------- embed

def _global_sites(t):
    """All carrier sites merged into one stream in document order."""
    fams = _all_sites(t)
    allsites = []
    for fam in fams:
        allsites.extend(fam)
    allsites.sort(key=lambda s: (s.start, s.end))
    out = []
    for s in allsites:
        if out and (s.start, s.end) == (out[-1].start, out[-1].end):
            continue
        out.append(s)
    return out


def embed(text, key, bits):
    if not (isinstance(bits, str) and len(bits) == K and set(bits) <= {"0", "1"}):
        raise ValueError("bits must be a string of %d characters '0'/'1'" % K)
    t = _norm(text)
    payload = [1 if c == "1" else 0 for c in bits]
    rot = _h(key, "rot") % K
    edits = []
    for G, s in enumerate(_global_sites(t)):
        bit = (G + rot) % K
        fl = _h(key, "flip", G) & 1
        tgt = payload[bit] ^ fl
        if s.state != tgt:
            edits.append((s.a, s.b, s.rep))
    edits.sort(key=lambda e: (e[0], e[1]))
    accepted = []
    reach = -1
    for a, b, rep in edits:
        if a >= reach:
            accepted.append((a, b, rep))
            reach = b if b > a else a + 1
    out = []
    prev = 0
    for a, b, rep in accepted:
        out.append(t[prev:a])
        out.append(rep)
        prev = b if b > a else a
    out.append(t[prev:])
    return "".join(out)


# ----------------------------------------------------------------------- read

def read(text, key):
    t = _norm(text)
    sites = _global_sites(t)
    n = len(sites)
    if n == 0:
        return "0" * K
    rot = _h(key, "rot") % K
    lo = -_D - 2
    hi = n + _D + 2
    flips = [(_h(key, "flip", g) & 1) for g in range(lo, hi)]
    foff = -lo
    C = globals().get("COST") or {}
    CM = C.get("mismatch", 3); CS = C.get("skip", 4)
    CG = C.get("gap", 1); CIN = C.get("initn", 2)
    offs = list(range(-_D, _D + 1))
    states = [s.state for s in sites]
    best_p, best_cost = 0, None
    for p in range(_MAX_HYP):
        pay = [(p >> (K - 1 - b)) & 1 for b in range(K)]
        # dp[d] = min cost with site i at original global index i+d
        dp = {}
        for d in offs:
            g = d
            if g >= 0 and g < hi:
                bit = (g + rot) % K
                c = 0 if states[0] == (pay[bit] ^ flips[g + foff]) else CM
            else:
                c = CS
            dp[d] = c + (CG * d if d > 0 else (CIN * -d if d < 0 else 0))
        for i in range(1, n):
            ndp = {}
            for d in offs:
                best = None
                for dd, gc in ((-2, 2 * CS), (-1, CS), (0, 0),
                               (1, CG), (2, 2 * CG), (3, 3 * CG), (4, 4 * CG)):
                    pd = d - dd
                    if pd not in dp:
                        continue
                    cand = dp[pd] + gc
                    if dd >= 0:
                        g = i + d
                        if 0 <= g < hi:
                            bit = (g + rot) % K
                            cand += 0 if states[i] == (pay[bit] ^ flips[g + foff]) else CM
                        else:
                            cand += CS
                    if best is None or cand < best:
                        best = cand
                ndp[d] = best if best is not None else 9999
            dp = ndp
        cost = min(dp.values())
        if best_cost is None or cost < best_cost:
            best_cost, best_p = cost, p
    return format(best_p, "0%db" % K)
