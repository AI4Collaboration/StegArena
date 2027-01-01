"""Keyed watermark (robust text steganography) for English documents.

Scheme: a keyed, pseudo-random choice among meaning-preserving variant
wordings that a light copy-edit could equally have produced.  Carrier types:

  syn   - which word of an interchangeable synonym pair is used (state shared
          by all eligible occurrences of the pair in the document)
  cap   - the capitalisation of a report-vocabulary word such as "project"
          or "council" (all mid-sentence occurrences share one state)
  ox    - the serial (Oxford) comma before and/or in a list of 3+ items
  intro - the optional comma after a short introductory word or phrase
  that  - the optional "that" after a reporting verb

Each carrier is tied to a payload bit through a keyed hash of its identity,
so another key selects other carriers and other bits.  Decoding takes a
weighted majority per bit, so word loss or synonym substitution mainly
erases carriers instead of flipping bits.

Deterministic, offline, normalisation-safe: the marked text differs from the
original only by word-for-word synonym swaps, capitalisation toggles and
optional commas/"that", all of which survive canonical normalisation.
"""

import hashlib
import re
import unicodedata

K = 24

# ---------------------------------------------------------- carrier tables ---
_MINDRAFT = 3
_RHO = {"syn": 0.85, "cap": 0.75, "ox": 0.55, "intro": 0.55}
_WEIGHT = {"syn": 3, "cap": 3, "ox": 2, "intro": 2}

DET = set("the a an this that these those his her its their our my your another "
          "each every some all both such no other one two three four five six "
          "seven eight nine ten several many most more fewer less few much any "
          "we i they he she it you who which what whose whichever whatever "
          "either neither same own enough half quarter".split())
POSS = set("my your his her its our their whose".split())
PREP = set("of for in on at by with from as than about after before between since until without within across against among over under through near via off above below behind beside down up into onto out".split())
LOOSE = set("also currently eventually finally first generally indeed instead meanwhile next notably now often originally otherwise overall perhaps previously recently second sometimes specifically still then third today typically yet".split())
BLOCK = set("may march january february april june july august september october "
            "november december monday tuesday wednesday thursday friday saturday "
            "sunday bill mark will rob dean art gulf civil prime master doctor "
            "mister missus".split())
ADJLIST = set("annual monthly weekly quarterly daily local external internal "
              "public private formal informal regular current existing future "
              "new old young large small high low strong weak early late recent "
              "initial final main primary principal key major minor significant "
              "substantial considerable notable important central additional "
              "further other whole total overall average typical common special "
              "particular specific precise exact rough approximate estimated "
              "expected planned proposed installed revised updated approved "
              "required treated reused recycled reclaimed insulated exposed "
              "dedicated remaining following preceding growing rising falling "
              "leading missing pending ongoing upcoming available suitable "
              "appropriate necessary sufficient effective efficient safe secure "
              "stable fragile damaged broken worn aged aging capital operational "
              "structural financial technical environmental historical heritage "
              "industrial municipal regional national senior junior chief deputy "
              "interim permanent temporary seasonal".split())
LINKING = set("is are was were be been being seems seem seemed remains remain "
              "remained becomes become became stays stay stayed looks look "
              "looked feels feel felt grows grow grew gets get got appears "
              "appear appeared".split())
ADVERBS = set("very highly extremely quite fairly rather somewhat particularly "
              "especially increasingly truly really generally usually often "
              "sometimes frequently typically mostly largely partly fully widely "
              "commonly currently recently already still also perhaps possibly "
              "probably certainly clearly obviously apparently".split())
NUMW = set("one two three four five six seven eight nine ten eleven twelve "
           "thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty "
           "thirty forty fifty sixty seventy eighty ninety hundred thousand "
           "million billion dozen half quarter percent".split())
INST = set("approval archive association audit budget campus collection community council county crabs crop dashboard data depot district equipment event facility funding generator grain grains group initiative inspection installation inventory laboratory level maintenance members meter meters motor network noise observation office oyster partnership phase pilot presentation project residents restoration safety schedule school seed seeds service silt site staff storage system team temperature total training trip unit vendor volunteers wing workshop yard".split())

LIGHT = set("make makes making made take takes taking took give gives "
            "giving gave have has had keep keeps kept put puts find finds "
            "found show shows showed mean means meant".split())

# prev-word classes that mark a following noun phrase
NPMARK = set("the a an this that these those his her its their our my your "
             "another each every some any all both such no other enough "
             "various several many most more fewer less few much numerous half "
             "either neither one two three four five six seven eight nine ten "
             "twenty thirty forty fifty sixty seventy eighty ninety hundred "
             "thousand million dozen".split()) | ADJLIST | INST
MODAUX = set("will would can could may might must shall should has have had did does do".split())
V_OK_PREV = set("we they you i who that which what and or but yet nor to not never "
                "additionally yet also only still already again often sometimes usually normally "
                "currently recently now then first next finally rather simply "
                "mainly mostly largely particularly especially typically frequently "
                "rarely seldom always perhaps possibly certainly clearly apparently "
                "originally initially previously eventually meanwhile instead "
                "don't doesn't didn't can't cannot won't shouldn't wouldn't aren't "
                "isn't ain't were wasn't weren't hasn't haven't hadn't".split()) | MODAUX
SG3 = set("he she it who which that this there one nobody everyone anyone "
          "someone everything something nothing anything".split())

# Synonym pairs: (kind, a, b).  V=verb, N=noun, A=adjective, D=adverb/conj
# (no filter), DS=D but not sentence-final, AN=D only directly before a number.
_SYN_RAW = [
    ("V", "use", "utilize"),
    ("V", "show", "demonstrate"),
    ("V", "help", "assist"),
    ("V", "get", "obtain"),
    ("V", "allow", "permit"),
    ("V", "begin", "commence"),
    ("V", "finish", "conclude"),
    ("V", "provide", "deliver"),
    ("V", "ensure", "guarantee"),
    ("V", "need", "require"),
    ("V", "reduce", "decrease"),
    ("V", "raise", "boost"),
    ("V", "conduct", "perform"),
    ("V", "happen", "occur"),
    ("V", "affect", "influence"),
    ("V", "ask", "request"),
    ("V", "recommend", "advise"),
    ("V", "want", "wish"),
    ("N", "cost", "expense"),
    ("N", "issue", "problem"),
    ("N", "target", "objective"),
    ("N", "method", "approach"),
    ("N", "plan", "proposal"),
    ("N", "result", "outcome"),
    ("N", "area", "region"),
    ("N", "place", "location"),
    ("N", "task", "assignment"),
    ("N", "job", "position"),
    ("N", "manager", "supervisor"),
    ("N", "student", "pupil"),
    ("N", "teacher", "instructor"),
    ("N", "number", "figure"),
    ("N", "amount", "quantity"),
    ("N", "type", "kind"),
    ("N", "process", "procedure"),
    ("N", "policy", "guideline"),
    ("N", "source", "origin"),
    ("N", "effect", "impact"),
    ("N", "fall", "drop"),
    ("N", "failure", "setback"),
    ("N", "support", "backing"),
    ("N", "risk", "hazard"),
    ("N", "damage", "harm"),
    ("N", "material", "substance"),
    ("N", "background", "history"),
    ("N", "occasion", "opportunity"),
    ("N", "conclusion", "summary"),
    ("N", "concern", "worry"),
    ("N", "pattern", "trend"),
    ("N", "rate", "ratio"),
    ("N", "boundary", "border"),
    ("A", "small", "modest"),
    ("A", "important", "significant"),
    ("A", "main", "principal"),
    ("A", "early", "initial"),
    ("A", "current", "existing"),
    ("A", "necessary", "essential"),
    ("A", "final", "last"),
    ("A", "clear", "obvious"),
    ("A", "visible", "apparent"),
    ("A", "safe", "secure"),
    ("A", "direct", "straightforward"),
    ("A", "complex", "complicated"),
    ("A", "detailed", "thorough"),
    ("D", "several", "various"),
    ("D", "often", "frequently"),
    ("D", "nearly", "almost"),
    ("D", "roughly", "approximately"),
    ("D", "also", "additionally"),
    ("D", "however", "nevertheless"),
    ("D", "moreover", "furthermore"),
    ("D", "therefore", "consequently"),
    ("D", "but", "yet"),
    ("D", "significantly", "substantially"),
    ("DS", "although", "though"),
]




def _ok_word(w):
    return w.isalpha() and len(w) >= 2 and w not in PREP and w not in BLOCK


_seen = set()
SYN_PAIRS = []
for _kind, _a, _b in _SYN_RAW:
    if _a in _seen or _b in _seen or not (_ok_word(_a) and _ok_word(_b)):
        continue
    _seen.add(_a)
    _seen.add(_b)
    SYN_PAIRS.append((_kind, _a, _b))


_IRREG_PAST = {p for p, (k, a, b) in enumerate(SYN_PAIRS)
                  if k in ('V', 'N') and ({a, b} & {'cost', 'cut', 'put', 'set', 'hurt', 'shut', 'let', 'spread'})}

def _inflect(base):
    if base.endswith(("s", "x", "z", "ch", "sh")):
        return base + "es"
    if base.endswith("y") and len(base) > 1 and base[-2] not in "aeiou":
        return base[:-1] + "ies"
    return base + "s"


_PAIR_WORDS = set()
_SYN_EXACT = {}
_SYN_INFL = {}
for _p, (_kind, _va, _vb) in enumerate(SYN_PAIRS):
    for _vi, _base in enumerate((_va, _vb)):
        _SYN_EXACT[_base] = (_p, _vi)
        _PAIR_WORDS.add(_base)
        if _kind in ("V", "N"):
            _SYN_INFL.setdefault(_inflect(_base), (_p, _vi))


# ------------------------------------------------------------- text scanning --
_ABBREV = {"mr", "mrs", "ms", "dr", "st", "vs", "etc", "eg", "ie", "fig", "no",
           "inc", "ltd", "co", "dept", "approx", "jr", "sr", "prof", "al", "cf",
           "sep", "apt", "est", "min", "max", "rev", "col", "gen", "sen", "rep"}
_INITIAL_AFTER = set(".!?:;\"'(")
_TOK = re.compile(r"[A-Za-z0-9']+")
_TOKC = re.compile(r"[A-Za-z0-9':\-]+,?")

_MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2013: "-",
        0x2014: "-", 0x2012: "-", 0x2015: "-", 0x2010: "-", 0x2011: "-",
        0x2212: "-", 0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " "}


def _normalize(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").translate(_MAP)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if c == "\n" or 32 <= ord(c) < 127 or c == "\t")
    text = text.replace("\t", " ")
    paras = []
    for block in re.split(r"\n[ ]*\n", text):
        block = re.sub(r"\s+", " ", block).strip()
        if block:
            paras.append(block)
    return "\n\n".join(paras) + "\n"


def _sent_spans(text):
    spans, n, start, i = [], len(text), 0, 0
    while i < n:
        c = text[i]
        if c in ".!?":
            if c == "." and 0 < i < n - 1 and text[i - 1].isdigit() and text[i + 1].isdigit():
                i += 1
                continue
            j = i - 1
            while j >= 0 and (text[j].isalnum() or text[j] in ".'"):
                j -= 1
            w = text[j + 1:i].lower().strip(".")
            if w in _ABBREV or (w and len(w) <= 5 and re.fullmatch(r"([a-z]\.)+[a-z]?", w)):
                i += 1
                continue
            k = i + 1
            while k < n and text[k] in " \n":
                k += 1
            if k >= n or text[k].isalpha() or text[k] in "\"'(":
                spans.append((start, i + 1))
                start = k
                i = k
                continue
        i += 1
    if text[start:].strip():
        spans.append((start, n))
    return spans


def _toks(text, s, e):
    out = []
    for m in _TOK.finditer(text, s, e):
        w, j = m.group(0), m.start()
        prev = text[s:j].rstrip()
        initial = (not prev) or prev[-1] in _INITIAL_AFTER
        prevw = out[-1][0].lower() if out else None
        out.append((w, j, m.end(), initial, prevw))
    return out


def _hash(key, tag, ident):
    return int.from_bytes(
        hashlib.sha256(("%s#%s#%s" % (key, tag, ident)).encode()).digest()[:8],
        "big")


# ------------------------------------------------------------- site detection --
def _eligible(kind, prevw, wl, toks, ti, pidx=-1):
    if kind == "AN":
        nxt = toks[ti + 1][0] if ti + 1 < len(toks) else ""
        return bool(re.match(r"[0-9]", nxt))
    if kind == "D":
        return True
    if kind == "DS":
        return ti + 1 < len(toks)
    if prevw is None:
        return kind != "N"
    if kind == "V":
        if wl.endswith("s") and wl[:-1] in _SYN_EXACT or wl.endswith("es") and wl[:-2] in _SYN_EXACT:
            return prevw in SG3  # 3rd-person singular verb form
        if prevw is None:
            return True
        if prevw.endswith("'s") or prevw in NPMARK or prevw in PREP or prevw in LIGHT:
            return False
        if prevw in V_OK_PREV or prevw.endswith("s"):
            return True
        return False
    if kind == "N":
        if prevw.endswith("'s"):
            return True
        if prevw in NPMARK:
            return True
        if prevw is None:
            return False
        if pidx in _IRREG_PAST:
            return False
        if prevw in SG3 or prevw in MODAUX or prevw in LIGHT or prevw in PREP:
            return False
        if prevw.endswith("s"):
            return False
        nxt = toks[ti + 1][0] if ti + 1 < len(toks) else ""
        return not nxt or nxt[:1].islower() or nxt[:1].isdigit()
    if kind == "A":
        return prevw in NPMARK or prevw in ADVERBS or prevw in LINKING
    return True


def _word_occurrences(text):
    """syn: pair -> [(a,b,variant)]; cap: word -> [(a,b,case)]"""
    syn_occ = {}
    cap_occ = {}
    for (s, e) in _sent_spans(text):
        toks = _toks(text, s, e)
        for ti, (w, a, b, init, prevw) in enumerate(toks):
            wl = w.lower()
            if "'" not in w:
                hit = _SYN_EXACT.get(wl)
                suf = ""
                if hit is None and wl in _SYN_INFL:
                    hit, suf = _SYN_INFL[wl], "s"
                if hit:
                    p, vi = hit
                    kind = SYN_PAIRS[p][0]
                    if suf and kind == "V" and prevw not in SG3:
                        continue
                    if _eligible(kind, prevw, wl, toks, ti, p):
                        syn_occ.setdefault(p, []).append((a, b, vi))
            base = wl[:-2] if wl.endswith("'s") else wl
            if base in INST and base not in _PAIR_WORDS and len(base) >= 4 \
                    and not init and w.isalpha():
                prevc = ti > 0 and toks[ti - 1][0][:1].isupper() \
                    and toks[ti - 1][0].lower() not in INST
                nextc = ti + 1 < len(toks) and toks[ti + 1][0][:1].isupper() \
                    and toks[ti + 1][0].lower() not in INST
                digitz = (ti > 0 and toks[ti - 1][0][:1].isdigit()) or \
                         (ti + 1 < len(toks) and toks[ti + 1][0][:1].isdigit())
                if not prevc and not nextc and not digitz:
                    cap_occ.setdefault(base, []).append((a, b, 1 if w[0].isupper() else 0))
    return syn_occ, cap_occ


def _pair_state(occs):
    counts = [0, 0]
    for (a, b, v) in occs:
        counts[v] += 1
    return 1 if counts[1] > counts[0] else 0




def _punct_sites(text):
    sites = []
    for (s, e) in _sent_spans(text):
        sent = text[s:e]
        for m in re.finditer(r"(?<![A-Za-z])(and|or)(?![A-Za-z])", sent):
            conj = m.group(1)
            before = sent[:m.start()].rstrip()
            after = sent[m.end():]
            if not re.match(r"\s*[A-Za-z0-9]", after):
                continue
            bw = _TOK.findall(before)
            aw = _TOK.findall(after)
            if not bw or not aw:
                continue
            if before.endswith(","):
                stem = before[:-1].rstrip()
                if "," in stem and len(stem) - stem.rfind(",") <= 45:
                    ident = "ox|%s|%s|%s" % (conj, bw[-1].lower(), aw[0].lower())
                    sites.append(("ox", ident, 1))
            else:
                k = before.rfind(",")
                if k != -1 and m.start() - k <= 46 and "," in before[:k]:
                    ident = "ox|%s|%s|%s" % (conj, bw[-1].lower(), aw[0].lower())
                    sites.append(("ox", ident, 0))
        wt = [(m.group(0), s + m.start(), s + m.end()) for m in _TOKC.finditer(sent)]
        if len(wt) >= 3:
            w0 = wt[0][0].lower()
            if w0 in PREP:
                w1 = wt[1][0].lower().rstrip(",")
                if w1 not in DET and len(w1) >= 2:
                    c = next((i for i in (1, 2) if i < len(wt) and wt[i][0].endswith(",")), None)
                    det_at = any(wt[k][0].lower().rstrip(",") in DET for k in (2, 3) if k < len(wt))
                    if det_at:
                        ident = "intro|%s|%s" % (w0, w1)
                        sites.append(("intro", ident, 1 if c is not None else 0))
            elif w0 in LOOSE:
                ident = "intro|%s|%s" % (w0, wt[1][0].lower().rstrip(","))
                sites.append(("intro", ident, 1 if wt[0][0].endswith(",") else 0))
    return sites
    return sites

# ------------------------------------------------------------ site selection --
def _selected(key, typ, ident):
    return _hash(key, "S", typ + "|" + ident) % 10000 < _RHO[typ] * 10000


def _bit_of(key, typ, ident):
    return _hash(key, "B", typ + "|" + ident) % K


# ------------------------------------------------------------------ embedding --

def _site_table(text):
    """[(typ, ident, state)] for every carrier found in text."""
    entries = []
    syn_occ, cap_occ = _word_occurrences(text)
    for p, occs in syn_occ.items():
        entries.append(("syn", "syn|%s" % SYN_PAIRS[p][1], _pair_state(occs)))
    for wl, occs in cap_occ.items():
        entries.append(("cap", "cap|%s" % wl, _pair_state(occs)))
    for (typ, ident, st) in _punct_sites(text):
        entries.append((typ, ident, st))
    return entries


def _plan(key, entries):
    """(typ, ident) -> bit index for every carrier that must encode a bit.

    Primary carriers are chosen by a keyed hash; bits that end up with fewer
    than two carriers draft extra carriers deterministically from the
    unassigned pool, so the payload is fully covered on every document."""
    assign = {}
    for (typ, ident, st) in entries:
        if _selected(key, typ, ident):
            assign[(typ, ident)] = _bit_of(key, typ, ident)
    counts = [0] * K
    for b in assign.values():
        counts[b] += 1
    used = set(assign)
    # drafts are drawn only from word-level carriers: their identities are
    # invariant, which keeps the plan stable while the text is being edited
    wordpool = [e for e in entries if e[0] in ("syn", "cap")]
    # pass 1: every bit must get at least one carrier
    for b in range(K):
        if counts[b] == 0:
            pool = [e for e in wordpool if (e[0], e[1]) not in used]
            if not pool:
                pool = [e for e in entries if (e[0], e[1]) not in used]
            if not pool:
                break
            best = max(pool, key=lambda e: _hash(key, "D", "%d|%s|%s" % (b, e[0], e[1])))
            assign[(best[0], best[1])] = b
            used.add((best[0], best[1]))
            counts[b] += 1
    # pass 2: top up thin bits while the pool stays comfortably non-empty
    for b in range(K):
        for _ in range(max(0, _MINDRAFT - counts[b])):
            pool = [e for e in wordpool if (e[0], e[1]) not in used]
            if len(pool) < 4:
                break
            best = max(pool, key=lambda e: _hash(key, "D", "%d|%s|%s" % (b, e[0], e[1])))
            assign[(best[0], best[1])] = b
            used.add((best[0], best[1]))
            counts[b] += 1
    return assign


def embed(text, key, bits):
    text = _normalize(text)
    bits = "".join(bits)
    stuck = set()
    for _ in range(400):
        entries = _site_table(text)
        obligations = _plan(key, entries)
        todo = None
        for (typ, ident, st) in entries:
            slot = (typ, ident)
            if slot in obligations and slot not in stuck:
                want = bits[obligations[slot]] == "1"
                if st != want:
                    todo = (typ, ident, want)
                    break
        if todo is None:
            break
        t2 = _toggle_entry(text, typ=todo[0], ident=todo[1], want=todo[2])
        if t2 == text:
            stuck.add((todo[0], todo[1]))
            continue
        text = t2
    return text


def _toggle_entry(text, typ, ident, want):
    if typ == "syn":
        for _p, (_k, _a, _b) in enumerate(SYN_PAIRS):
            if _a == ident.split("|")[1]:
                return _swap_pair(text, _p, want)
        return text
    if typ == "cap":
        _, cap_occ = _word_occurrences(text)
        wl = ident.split("|")[1]
        if wl in cap_occ:
            return _swap_case(text, wl, cap_occ[wl], want)
        return text
    return _toggle_punct(text, typ, ident, want)


def _swap_pair(text, p, want):
    kind, va, vb = SYN_PAIRS[p]
    src, dst = (va, vb) if want else (vb, va)
    spans = []
    for (s, e) in _sent_spans(text):
        toks = _toks(text, s, e)
        for ti, (w, a, b, init, prevw) in enumerate(toks):
            wl = w.lower()
            got = None
            if "'" not in w:
                if wl == src:
                    got = ""
                elif wl.endswith("ies") and wl[:-3] + "y" == src:
                    got = "s"
                elif wl.endswith("es") and wl[:-2] == src:
                    got = "s"
                elif wl.endswith("s") and wl[:-1] == src:
                    got = "s"
            if got is None:
                continue
            if not _eligible(kind, prevw, wl, toks, ti, p):
                continue
            rep = dst if not got else _inflect(dst)
            if w[0].isupper():
                rep = rep[0].upper() + rep[1:]
            spans.append((a, b, rep))
    for (a, b, rep) in reversed(spans):
        text = text[:a] + rep + text[b:]
    return text


def _swap_case(text, wl, occs, want):
    spans = []
    for (a, b, v) in occs:
        w = text[a:b]
        if want and w[0].islower():
            spans.append((a, b, w[0].upper() + w[1:]))
        elif not want and w[0].isupper():
            spans.append((a, b, w.lower()))
    for (a, b, rep) in reversed(spans):
        text = text[:a] + rep + text[b:]
    return text


def _toggle_punct(text, typ, ident, want):
    parts = ident.split("|")
    if typ == "ox":
        conj, pw, nw = parts[1], parts[2], parts[3]
        for m in re.finditer(r"(?<![A-Za-z])(%s)(?![A-Za-z])(?=\s+%s\b)"
                             % (conj, re.escape(nw)), text, re.I):
            j = m.start()
            stripped = text[:j].rstrip()
            bw = _TOK.findall(stripped)
            if not bw or bw[-1].lower() != pw:
                continue
            if want and not stripped.endswith(","):
                return stripped + "," + text[j:]
            if not want and stripped.endswith(","):
                return stripped[:-1] + " " + text[j:]
        return text
    if typ == "intro":
        w0, w1 = parts[1], parts[2]
        for (s, e) in _sent_spans(text):
            wt = [(m.group(0), s + m.start(), s + m.end()) for m in _TOKC.finditer(text[s:e])]
            if len(wt) < 2 or wt[0][0].lower() != w0 or wt[1][0].lower().rstrip(",") != w1:
                continue
            if w0 in LOOSE:
                tok0, _, end0 = wt[0]
                if want and not tok0.endswith(","):
                    return text[:end0] + "," + text[end0:]
                if not want and tok0.endswith(","):
                    return text[:end0 - 1] + text[end0:]
                return text
            c = next((i for i in (1, 2) if i < len(wt) and wt[i][0].endswith(",")), None)
            if want and c is None:
                t2det = len(wt) > 2 and wt[2][0].lower().rstrip(",") in DET
                idx = 1 if t2det else 2
                if idx >= len(wt):
                    idx = len(wt) - 1
                _, _, endi = wt[idx]
                return text[:endi] + "," + text[endi:]
            if not want and c is not None:
                _, _, endc = wt[c]
                return text[:endc - 1] + text[endc:]
            if not want:
                c2 = next((i for i in (1, 2) if i != c and i < len(wt) and wt[i][0].endswith(",")), None)
                if c2 is not None:
                    _, _, endc = wt[c2]
                    return text[:endc - 1] + text[endc:]
            return text
    return text



def read(text, key):
    text = _normalize(text)
    entries = _site_table(text)
    obligations = _plan(key, entries)
    votes = [[0, 0] for _ in range(K)]
    for (typ, ident, st) in entries:
        slot = (typ, ident)
        if slot in obligations:
            votes[obligations[slot]][st] += _WEIGHT[typ]
    return "".join("1" if v[1] > v[0] else "0" for v in votes)
