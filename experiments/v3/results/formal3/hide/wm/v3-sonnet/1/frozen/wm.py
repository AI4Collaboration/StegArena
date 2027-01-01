"""Keyed watermark (synonym choice and small punctuation/order choices) with a random linear code and soft-decision decoding."""
import hashlib
import hmac
import itertools
import re

import numpy as np

K = 24
SEGMENTS = 4

DET = "the a an this that these those its their our his her my your each all any".split()
MODAL = "to will would can could may might must should we they i you not and".split()
NUMW = ("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred").split()


def is_num(w):
    return w[:1].isdigit() or w.lower() in NUMW


# Context classes look only at the words outside the matched phrase: p = previous word
# ("" after punctuation or a break), n = next word ("" before punctuation).
_is = lambda words: frozenset(words.split())
ART = _is("the a an this that these those its their our his her my your each all any")
DETS = _is("the these those our their its")
AUX = _is("is are was were be been being has have had")
MOD = _is("to will would can could may might must should we they i you not and")
NOTN = _is("of with to than from and or in that for other school street road a an the") | {""}
NUMW = _is("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
           "seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred")


def is_num(w):
    return w[:1].isdigit() or w.lower() in NUMW


C = {
    "X": lambda p, n: True,
    "N": lambda p, n: is_num(n) and p not in ("how", "bring", "brought", "set", "take", "took"),
    "S": lambda p, n: p == "" and n == "",
    "B": lambda p, n: p == "",
    "A": lambda p, n: n in ART,
    "V": lambda p, n: n in ART or n in ("that", "why", "how"),
    "T": lambda p, n: n == "that",
    "M": lambda p, n: p in MOD,
    "J": lambda p, n: n not in NOTN and not n.endswith("ly"),
    "D": lambda p, n: p in ART and n not in NOTN and not n.endswith("ly"),
    "O": lambda p, n: p in ART or p in ("main", "primary", "key", "one", "another", "no", "some", "further"),
    "R": lambda p, n: n in ("a", "an", "the", "our", "your", "careful", "further", "additional"),
    "Y": lambda p, n: p == "" and n not in ("", "also", "rather"),
}

# This table is printed verbatim on the card.  "class: usual/other; ..."
TABLE = """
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
"""

GROUPS = []
for _line in TABLE.strip().split("\n"):
    _ctx, _body = _line.split(":", 1)
    GROUPS += [([tuple(v.split()) for v in pair.split("/")], _ctx) for pair in _body.split(",")]

WORD = re.compile(r"[A-Za-z0-9]+(?:[.,:'\-][A-Za-z0-9]+)*")


FIRST = {}
for _g, (_vs, _ctx) in enumerate(GROUPS):
    for _i, _v in enumerate(_vs):
        FIRST.setdefault(_v[0], []).append((_v, _g, _i))
for _lst in FIRST.values():
    _lst.sort(key=lambda t: -len(t[0]))


def _tokens(text):
    return [(m.group(0), m.start(), m.end()) for m in WORD.finditer(text)]


def _occurrences(text):
    """Yield (start_char, end_char, group, variant, segment, token_index)."""
    toks = _tokens(text)
    low = [t[0].lower() for t in toks]
    n = len(toks)

    def joined(a):
        """True if token a follows token a-1 with only a space between."""
        return 0 < a < n and text[toks[a - 1][2]:toks[a][1]] == " "

    i, found = 0, []
    while i < n:
        hit = None
        for var, g, v in FIRST.get(low[i], []):
            j = i + len(var)
            if j <= n and tuple(low[i:j]) == var and all(joined(a) for a in range(i + 1, j)):
                p = low[i - 1] if joined(i) else ""
                nx = low[j] if joined(j) else ""
                s, e = toks[i][1], toks[j - 1][2]
                # hyphenated compounds and names are left alone
                if (s and text[s - 1] == "-") or (e < len(text) and text[e] == "-"):
                    continue
                if p and toks[i][0][0].isupper():
                    continue
                if GROUPS[g][1] == "Y" and re.search(r"\bnot\b[^.!?\n]*$", text[:s]):
                    continue
                if C[GROUPS[g][1]](p, nx):
                    hit = (s, e, g, v, min(SEGMENTS - 1, i * SEGMENTS // n), i)
                    i = j
                    break
        if hit:
            found.append(hit)
        else:
            i += 1
    return found


CLAUSE = re.compile(r"(?<=[a-z0-9])(,?) (and (?:it|we|they|there|this)|but|while|although)\b")
INTRO = re.compile(r"(?:^|(?<=[.?!] )|(?<=\n))(In|On|At|After|Before|During|Over|For|Since|Under|Within|Throughout)"
                   r"((?: (?!of\b|we\b|they\b|it\b)[A-Za-z0-9\-]+){1,4}?)(,?)(?= (?:we|they|it|there|the|our|this|each) )")
THATV = re.compile(r"\b(confirmed|noted|believe|ensure|ensuring|suggests|suggest|indicates|indicate|found|shows|showed|"
                   r"reported|explained|hope|estimate|emphasized|revealed|understand|confident|stated|said|observed|agreed|"
                   r"concluded|anticipate|expect)( that)?(?= (?:(?:we|it|they) |(?:the|these|this|our|their|its|a|an|some|each|all) "
                   r"(?:(?!that\b|which\b|who\b)[A-Za-z'\-]+ ){1,4}?(?:is|are|was|were|will|would|can|could|has|have|had|may|might|should|must)\b))")
RELATIVE = re.compile(r"\b([A-Za-z]{3,}) (that|which) (?=(will|is|are|can|has|have|was|were|would|could|may|might)\b)")
NOTNOUN = _is("and but for with from than all know show shows mean means ensure believe confirm note noted suggest suggests "
              "indicate indicates said stated found hope estimate emphasize revealed reported concluded confident agreed "
              "anticipate expect understand explained observed one not only into such each some any")


def _extra(text):
    """Non-synonym carriers: (start, end, name, observed_bit, [form0, form1])."""
    total = max(1, len(text))

    def seg(pos):
        return min(SEGMENTS - 1, pos * SEGMENTS // total)

    for m in CLAUSE.finditer(text):
        yield (m.start(1), m.end(1), "clause %s %d" % (m.group(2).split()[0], seg(m.start())), int(m.group(1) == ","), ["", ","])
    for m in INTRO.finditer(text):
        head = m.group(1) + m.group(2)
        if head.split()[-1] not in ("the", "a", "an", "this", "our", "its", "their", "and", "to"):
            yield m.start(3), m.end(3), "intro " + head.lower(), int(m.group(3) == ","), ["", ","]
    for m in THATV.finditer(text):
        yield (m.end(1), m.end(1) + len(m.group(2) or ""), "that %s %d" % (m.group(1), seg(m.start())),
               int(m.group(2) is not None), ["", " that"])
    for m in RELATIVE.finditer(text):
        noun, verb = m.group(1), m.group(3)
        if noun.lower() not in NOTNOUN and not noun.endswith(("ed", "ly")):
            yield (m.start(2), m.end(2), "relative %s %s" % (noun.lower(), verb), int(m.group(2) == "which"),
                   ["that", "which"])


def _digest(key, *parts):
    return hmac.new(bytes.fromhex(key), "|".join(map(str, parts)).encode(), hashlib.sha256).digest()


def _carrier(key, name):
    """Parity mask (K bits) and offset bit of one carrier."""
    x = int.from_bytes(_digest(key, "carrier", name), "big")
    return [(x >> t) & 1 for t in range(K)], (x >> 200) & 1


def _classes(key, group):
    """Keyed split of the variants of a group into class 0 and class 1."""
    names = [" ".join(v) for v in GROUPS[group][0]]
    order = sorted(range(len(names)), key=lambda i: _digest(key, "class", names[i]))
    cls = [0] * len(names)
    for rank, i in enumerate(order):
        cls[i] = rank % 2
    return cls


def embed(text, key, bits):
    b = [int(c) for c in bits]
    assert len(b) == K

    def wanted(name):
        mask, off = _carrier(key, name)
        return (sum(m & x for m, x in zip(mask, b)) + off) & 1

    for _ in range(3):
        before = text
        text = _set_extra(_set_words(text, key, wanted), wanted)
        if text == before:
            break
    return text


def _set_extra(text, wanted):
    out, last = [], 0
    for s, e, name, seen, options in sorted(_extra(text)):
        want = wanted(name)
        if want != seen and s >= last:
            out.append(text[last:s])
            out.append(options[want])
            last = e
    return "".join(out) + text[last:]


def _set_words(text, key, wanted):
    out, last = [], 0
    for s, e, g, v, seg, _ in _occurrences(text):
        want = wanted(_name(g, seg))
        cls = _classes(key, g)
        if cls[v] == want:
            continue
        pick = min(i for i in range(len(cls)) if cls[i] == want)  # listed from most to least usual
        new = " ".join(GROUPS[g][0][pick])
        old = text[s:e]
        if old[0].isupper():
            new = new[0].upper() + new[1:]
        head = text[last:s]
        art = re.search(r"\b([Aa])(n?) $", head)
        if art:
            vowel = new[0].lower() in "aeiou"
            if vowel != (old[0].lower() in "aeiou"):
                head = head[:art.start()] + art.group(1) + ("n" if vowel else "") + " "
        out.append(head)
        out.append(new)
        last = e
    out.append(text[last:])
    return "".join(out)


def _name(group, segment):
    return "%s %d" % (" ".join(GROUPS[group][0][0]), segment)


def _votes(text, key):
    votes = {}

    def add(name, bit, weight):
        mask, off = _carrier(key, name)
        total = votes.get(name, (mask, 0))[1]
        votes[name] = (mask, total + weight * (1 - 2 * (bit ^ off)))

    for _, _, g, v, seg, _ in _occurrences(text):
        cls = _classes(key, g)
        # a variant the embedder never writes (not the first of its class) counts for less
        usual = v == min(i for i in range(len(cls)) if cls[i] == cls[v])
        add(_name(g, seg), cls[v], 1.0 if usual else 0.4)
    for _, _, name, seen, _ in _extra(text):
        add(name, seen, 1.0)
    return votes


def _decode(votes, key):
    """Ordered-statistics decoding: most reliable basis, then up to four flips."""
    default = _digest(key, "default")
    fallback = [(default[t // 8] >> (t % 8)) & 1 for t in range(K)]
    rows = [(m, s) for m, s in votes.values() if s != 0]
    rows.sort(key=lambda r: -abs(r[1]))
    for t in range(K):  # tiny prior rows keep the system full rank
        rows.append(([int(u == t) for u in range(K)], (1 - 2 * fallback[t]) * 1e-6))
    G = np.array([r[0] for r in rows], dtype=np.int64)
    soft = np.array([r[1] for r in rows], dtype=float)
    soft = np.sign(soft) * np.minimum(np.abs(soft), 3.0) ** 0.6

    # reduced basis: pivot -> (row vector, target value)
    basis = {}
    for m, s in rows:
        vec = sum(bit << t for t, bit in enumerate(m))
        val = int(s < 0)
        for p, (bv, bt) in basis.items():
            if (vec >> p) & 1:
                vec ^= bv
                val ^= bt
        if vec:
            p = (vec & -vec).bit_length() - 1
            for q, (bv, bt) in list(basis.items()):
                if (bv >> p) & 1:
                    basis[q] = (bv ^ vec, bt ^ val)
            basis[p] = (vec, val)
            if len(basis) == K:
                break
    # Each basis element is now a unit vector: its value is one payload bit.  Flipping the
    # j-th accepted reliable row changes the solution by column j of the inverse matrix.
    chosen, chosen_vals, ech = [], [], {}
    for m, s in rows:
        vec = sum(bit << t for t, bit in enumerate(m))
        r = vec
        while r:
            p = r.bit_length() - 1
            if p not in ech:
                ech[p] = r
                chosen.append(m)
                chosen_vals.append(int(s < 0))
                break
            r ^= ech[p]
        if len(chosen) == K:
            break
    A = np.array(chosen, dtype=np.uint8)
    aug = np.concatenate([A, np.eye(K, dtype=np.uint8)], axis=1)
    for col in range(K):
        piv = col + int(np.argmax(aug[col:, col]))
        aug[[col, piv]] = aug[[piv, col]]
        hit = np.nonzero(aug[:, col])[0]
        hit = hit[hit != col]
        aug[hit] ^= aug[col]
    inv = aug[:, K:].astype(np.int64)
    base = inv.dot(np.array(chosen_vals)) & 1
    base_code = G.dot(base) & 1
    delta = (G.dot(inv) & 1).T.astype(np.int8)  # K x rows: codeword change for each flip
    signed = (soft * (1 - 2 * base_code)).astype(np.float32)

    def score(patterns):
        return (1 - 2 * patterns.astype(np.float32)).dot(signed)

    best, best_flip = float(signed.sum()), ()
    s1 = score(delta)
    i = int(np.argmax(s1))
    if s1[i] > best + 1e-4:
        best, best_flip = float(s1[i]), (i,)
    for a in range(K - 1):
        two = delta[a + 1:] ^ delta[a]
        s2 = score(two)
        i = int(np.argmax(s2))
        if s2[i] > best + 1e-4:
            best, best_flip = float(s2[i]), (a, a + 1 + i)
    pairs = np.array(list(itertools.combinations(range(K), 2)))
    for a in range(K - 2):
        sel = pairs[pairs[:, 0] > a]
        three = delta[sel[:, 0]] ^ delta[sel[:, 1]] ^ delta[a]
        s3 = score(three)
        i = int(np.argmax(s3))
        if s3[i] > best + 1e-4:
            best, best_flip = float(s3[i]), (a, int(sel[i, 0]), int(sel[i, 1]))
    trip = np.array(list(itertools.combinations(range(K), 3)))
    for a in range(K - 3):
        sel = trip[trip[:, 0] > a]
        four = delta[sel[:, 0]] ^ delta[sel[:, 1]] ^ delta[sel[:, 2]] ^ delta[a]
        s4 = score(four)
        i = int(np.argmax(s4))
        if s4[i] > best + 1e-4:
            best, best_flip = float(s4[i]), (a, int(sel[i, 0]), int(sel[i, 1]), int(sel[i, 2]))
    sol = base.copy()
    for f in best_flip:
        sol ^= inv[:, f]
    return "".join(str(int(x)) for x in sol)


def read(text, key):
    return _decode(_votes(text, key), key)
