"""Keyed text watermark.

The mark is carried by short, natural quantity phrases inserted into
sentences.  Each phrase has a relation word (about / more than / ...) and a
spelled-out small number.  A 12-bit payload is split into four 3-bit symbols;
each symbol is repeated three times, with the relation identifying its
position and the number identifying its value.  Everything is keyed.
"""
from __future__ import annotations

import hashlib
import re
from random import Random

K = 12

# ---------------------------------------------------------------------------
# key material

_VALUE_POOL = [
    (13, "thirteen"), (17, "seventeen"), (19, "nineteen"),
    (20, "twenty"), (30, "thirty"), (40, "forty"), (50, "fifty"),
    (60, "sixty"), (70, "seventy"), (80, "eighty"), (90, "ninety"),
]

# Concept id is the code position.  The first phrase is used by embed;
# all of them are accepted by read.
_REL = [
    ["about", "around", "approximately", "roughly", "close to", "an estimated",
     "estimated", "or so", "more or less"],
    ["more than", "over", "above", "exceeding", "in excess of", "greater than",
     "or more", "at least", "no less than", "not less than", "minimum of"],
    ["fewer than", "less than", "under", "below", "shy of", "or fewer",
     "or less", "at most", "no more than", "maximum of", "up to"],
    ["exactly", "precisely", "just", "only", "specifically"],
]

# Preferred surface forms used when placing three copies of each concept.
_EMBED_REL = [
    ["about", "around", "approximately"],
    ["more than", "greater than", "above"],
    ["fewer than", "less than", "below"],
    ["exactly", "just", "only"],
]

# Fallback clauses use a different surface form from the primary ones.
_FALLBACK_REL = ["roughly", "over", "under", "precisely"]

_NUMWORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
    "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}
_TENS = {20, 30, 40, 50, 60, 70, 80, 90}


def _rng(key: str, salt: str) -> Random:
    h = hashlib.sha256(("wm-v1|%s|%s" % (key, salt)).encode("utf-8")).digest()
    return Random(int.from_bytes(h, "big"))


def _key_data(key: str):
    """Return value words indexed by symbol, and value->symbol map."""
    r = _rng(key, "values")
    pool = list(_VALUE_POOL)
    r.shuffle(pool)
    chosen = pool[:8]
    # Random isomorphism between the eight words and the 3-bit symbols.
    perm = list(range(8))
    r.shuffle(perm)
    word_by_symbol = [None] * 8
    value_by_symbol = [None] * 8
    value_to_symbol = {}
    for word_index, (value, word) in enumerate(chosen):
        s = perm[word_index]
        word_by_symbol[s] = word
        value_by_symbol[s] = value
        value_to_symbol[value] = s
    return word_by_symbol, value_by_symbol, value_to_symbol


def _encode_symbols(data):
    return list(data)


def _bits_to_data(bits):
    return [int(bits[i:i + 3], 2) for i in range(0, K, 3)]


def _data_to_bits(data):
    return "".join(format(x & 7, "03b") for x in data)


# ---------------------------------------------------------------------------
# light-weight text handling

_WORD = re.compile(r"[A-Za-z]+|\d[\d,]*|[.!?;:]")
_PLURAL = re.compile(r"\b([A-Za-z]{3,}s)\b")

_NOT_PLURAL = set("""
was has is this these those its ours yours theirs hers always perhaps sometimes
across unless towards afterwards nowadays whereas nevertheless nonetheless besides
upwards downwards forwards backwards business process address class glass press
access progress success series species news means physics mathematics economics
politics ethics status campus bonus focus virus basis analysis crisis thesis
hypothesis consensus apparatus gas bias canvas chaos lens miss boss loss cross
gross mass pass witness readiness happiness darkness kindness illness weakness
richness hardness softness business carefulness usefulness awareness
""".split())
_DET = {"the", "these", "those"}
_QUANT = {"some", "several", "many", "most", "all", "any", "no", "few", "both",
          "various", "numerous", "multiple", "such"}
_POSS = {"its", "their", "our", "your", "his", "her", "my"}


def _plural_ok(word: str) -> bool:
    w = word.lower()
    if len(w) < 4 or not w.endswith("s") or w in _NOT_PLURAL:
        return False
    if w.endswith(("ss", "us", "is")):
        return False
    return True


def _tokens(s: str):
    return [(m.group(0), m.start(), m.end()) for m in _WORD.finditer(s)]


def _adjective_like(w):
    if len(w) < 4:
        return False
    return w.endswith(("al", "ial", "ive", "ous", "ful", "ic", "able", "ible",
                       "ary", "ory", "ent", "ant", "ish", "less", "like")) or w in {
        "local", "public", "private", "major", "minor", "new", "old", "small",
        "large", "long", "short", "high", "low", "main", "former", "current",
        "recent", "total", "full", "key", "safe", "wide", "rural", "urban",
    }


def _sentence_spans(para):
    # Split after . ! ? only when followed by whitespace or end, so decimals
    # such as 4.86 and times such as 7:15 stay intact.  Do not split common
    # abbreviations or initials.
    abbr = {"mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "mt", "vs",
            "etc", "inc", "ltd", "co", "corp", "no", "fig", "figs", "dept",
            "univ", "ave", "blvd", "rd", "apt", "suite", "est", "min", "max",
            "sec", "hr", "am", "pm", "approx", "jan", "feb", "mar", "apr",
            "jun", "jul", "aug", "sep", "sept", "oct", "nov", "dec"}
    spans = []
    start = 0
    for m in re.finditer(r"[.!?]+(?=\s|$)", para):
        pre = para[:m.start()]
        wm = re.search(r"([A-Za-z]+)$", pre)
        word = wm.group(1).lower() if wm else ""
        if word in abbr or (len(word) == 1 and word.isalpha()):
            continue
        spans.append((start, m.end()))
        start = m.end()
    if start < len(para):
        spans.append((start, len(para)))
    return spans or [(0, len(para))]


def _select_sites(paragraphs, key, needed):
    """Pick (paragraph, sentence, anchor/noun) sites, one per sentence."""
    r = _rng(key, "sites")
    candidates = []
    for pi, para in enumerate(paragraphs):
        spans = _sentence_spans(para)
        for si, (a, b) in enumerate(spans):
            sent = para[a:b]
            toks = _tokens(sent)
            for ti, (tok, ts, te) in enumerate(toks):
                if not _plural_ok(tok) or not tok.islower():
                    continue
                # Do not take the first part of a hyphenated compound.
                if (ts > 0 and sent[ts - 1] == "-") or (te < len(sent) and sent[te] == "-"):
                    continue
                anchor = None
                # Usually the noun is directly after its determiner.  Allow
                # one clearly adjective-like word in between; this avoids
                # mistaking third-person verbs ("the design retains") for
                # plural nouns.
                if ti > 0:
                    w = toks[ti - 1][0].lower()
                    if w in (_DET | _QUANT | _POSS):
                        anchor = ti - 1
                    elif ti > 1 and _adjective_like(w) and toks[ti - 2][0].lower() in (_DET | _QUANT | _POSS):
                        anchor = ti - 2
                at_start = (ti == 0 and not sent[:ts].strip())
                if anchor is None and not at_start:
                    continue
                jitter = r.random()
                candidates.append((jitter, pi, si, a, b, sent, ts, te, tok,
                                   anchor, at_start))
    candidates.sort(key=lambda x: x[0])
    chosen = []
    used_sent = set()
    for c in candidates:
        key_sent = (c[1], c[2])
        if key_sent in used_sent:
            continue
        # Keep insertions apart so two nearby phrases cannot look like one
        # long inserted passage.
        if any(pi == c[1] and abs(si - c[2]) <= 1 for pi, si in used_sent):
            continue
        used_sent.add(key_sent)
        chosen.append(c)
        if len(chosen) >= needed:
            break
    return chosen


def _apply_site(sent, ts, te, noun, anchor, at_start, rel, numword):
    toks = _tokens(sent)
    phrase = rel + " " + numword
    if anchor is not None and anchor < len(toks):
        w = toks[anchor][0].lower()
        pa, pb = toks[anchor][1], toks[anchor][2]
        if w in _POSS:
            if pa == 0:
                phrase = phrase[0].upper() + phrase[1:]
            return sent[:pa] + phrase + " of " + sent[pa:]
        p = phrase
        if pa == 0:
            p = p[0].upper() + p[1:]
        return sent[:pa] + p + sent[pb:]
    # Sentence-initial bare plural.
    p = phrase[0].upper() + phrase[1:] if at_start else phrase
    return sent[:ts] + p + " " + sent[ts:]


def _fallback_append(sent, rel, numword):
    w = "in " + rel + " " + numword + " cases"
    m = re.search(r"[.!?]+\s*$", sent)
    if m:
        return sent[:m.start()] + ", " + w + sent[m.start():]
    return sent + ", " + w


# ---------------------------------------------------------------------------
# embed / read

def embed(text: str, key: str, bits: str) -> str:
    bits = (bits or "").strip()
    if len(bits) != K or any(c not in "01" for c in bits):
        raise ValueError("bits must be %d characters of 0/1" % K)
    word_by_symbol, _, _ = _key_data(key)
    data = _bits_to_data(bits)
    cw = _encode_symbols(data)

    # Preserve paragraph layout while editing sentences.
    paragraphs = re.split(r"\n[ \t]*\n", text)
    # Three copies of every symbol make the mark survive random word deletion.
    specs = [(slot, copy) for slot in range(4) for copy in range(3)]
    sites = _select_sites(paragraphs, key, len(specs))
    # Organise edits by paragraph/sentence.
    edits = {}
    used = set()
    for (slot, copy), c in zip(specs, sites):
        _, pi, si, a, b, sent, ts, te, noun, anchor, at_start = c
        rel = _EMBED_REL[slot][copy % len(_EMBED_REL[slot])]
        numword = word_by_symbol[cw[slot]]
        new_sent = _apply_site(sent, ts, te, noun, anchor, at_start, rel, numword)
        edits[(pi, si)] = (a, b, new_sent)
        used.add((pi, si))
    # If a document offers too few suitable noun phrases, add the remaining
    # carriers as short, grammatical clauses.  Long sentences are preferred.
    if len(sites) < len(specs):
        r = _rng(key, "fallback")
        pool = []
        for pi, para in enumerate(paragraphs):
            spans = _sentence_spans(para)
            for si, (a, b) in enumerate(spans):
                if (pi, si) in used:
                    continue
                sent = para[a:b]
                alpha = re.findall(r"[A-Za-z]+", sent)
                lower = [w for w in alpha if w[0].islower()]
                caps = [w for w in alpha if w[0].isupper()]
                if len(alpha) >= 8 and len(lower) >= 4 and len(caps) <= max(2, int(0.5 * len(alpha))):
                    pool.append((r.random(), pi, si, a, b, sent))
        # Prefer sentences that are not next to an existing insertion.
        def _near_used(c):
            _, pi, si = c[0], c[1], c[2]
            return any(pi == p and abs(si - s) <= 1 for p, s in used)
        pool.sort(key=lambda x: (_near_used(x), x[0]))
        left = specs[len(sites):]
        for (slot, copy), c in zip(left, pool[:len(left)]):
            _, pi, si, a, b, sent = c
            rel = _FALLBACK_REL[slot]
            numword = word_by_symbol[cw[slot]]
            edits[(pi, si)] = (a, b, _fallback_append(sent, rel, numword))
            used.add((pi, si))

    out_paras = []
    for pi, para in enumerate(paragraphs):
        if not any(k[0] == pi for k in edits):
            out_paras.append(para)
            continue
        pieces = []
        last = 0
        sent_spans = _sentence_spans(para)
        for si, (a, b) in enumerate(sent_spans):
            pieces.append(para[last:a])
            if (pi, si) in edits:
                pieces.append(edits[(pi, si)][2])
            else:
                pieces.append(para[a:b])
            last = b
        pieces.append(para[last:])
        out_paras.append("".join(pieces))
    return "\n\n".join(out_paras)


def _parse_number(toks, i):
    tok = toks[i][0].lower()
    if tok.isdigit() or re.fullmatch(r"\d[\d,]*", tok):
        return int(tok.replace(",", "")), 1
    if tok in _NUMWORDS:
        val = _NUMWORDS[tok]
        used = 1
        if val in _TENS and i + 1 < len(toks):
            nxt = toks[i + 1][0].lower()
            if nxt in _NUMWORDS and 1 <= _NUMWORDS[nxt] <= 9:
                val += _NUMWORDS[nxt]
                used = 2
        return val, used
    return None, 0


def _observations(text, key):
    word_by_symbol, value_by_symbol, value_to_symbol = _key_data(key)
    toks = _tokens(text)
    # all phrases, longest first at a given starting token
    phrases = []
    for concept, variants in enumerate(_REL):
        for v in variants:
            ws = tuple(x.lower() for x in v.split())
            phrases.append((ws, concept))
    phrases.sort(key=lambda x: -len(x[0]))
    obs = [dict() for _ in range(4)]
    i = 0
    n = len(toks)
    while i < n:
        tok = toks[i][0]
        if not tok[0].isalpha():
            i += 1
            continue
        found = None
        low = tok.lower()
        for ws, concept in phrases:
            if i + len(ws) > n:
                continue
            if all(toks[i + j][0].lower() == ws[j] for j in range(len(ws))):
                found = (ws, concept)
                break
        if not found:
            i += 1
            continue
        ws, concept = found
        j = i + len(ws)
        # Look a short distance ahead, not across a sentence end.
        number = None
        steps = 0
        while j < n and steps < 6:
            t = toks[j][0]
            if t in ".!?":
                break
            if t[0].isdigit() or t.lower() in _NUMWORDS:
                number, used = _parse_number(toks, j)
                break
            if t[0].isalpha():
                steps += 1
            j += 1
        if number is not None and number in value_to_symbol:
            s = value_to_symbol[number]
            obs[concept][s] = obs[concept].get(s, 0) + 1
        i += len(ws)

    # Also accept paraphrases that put the number first: "30 cases or fewer".
    for i, (tok, _, _) in enumerate(toks):
        if not (tok[0].isdigit() or tok.lower() in _NUMWORDS):
            continue
        number, used = _parse_number(toks, i)
        if number is None or number not in value_to_symbol:
            continue
        j = i + used
        steps = 0
        while j < n and steps < 6:
            t = toks[j][0]
            if t in ".!?":
                break
            if t[0].isalpha():
                low = t.lower()
                found2 = None
                for ws, concept in phrases:
                    if j + len(ws) > n:
                        continue
                    if all(toks[j + k][0].lower() == ws[k] for k in range(len(ws))):
                        found2 = (ws, concept)
                        break
                if found2:
                    ws, concept = found2
                    s = value_to_symbol[number]
                    obs[concept][s] = obs[concept].get(s, 0) + 1
                    break
                steps += 1
            j += 1
    return obs


def read(text: str, key: str) -> str:
    obs = _observations(text, key)
    # No carrier at all: return key-dependent noise, never a fixed payload.
    if not any(obs):
        r = _rng(key, "empty")
        return "".join(str(r.randrange(2)) for _ in range(K))

    best = None
    best_cost = None
    import itertools
    for data in itertools.product(range(8), repeat=4):
        cw = _encode_symbols(data)
        cost = 0.0
        for j in range(4):
            cand = obs[j]
            if not cand:
                cost += 1.25       # erasure
            elif cw[j] in cand:
                # Prefer a frequently seen candidate a little.
                cost -= min(cand[cw[j]], 3) * 0.01
            else:
                cost += 1.0
        if best_cost is None or cost < best_cost:
            best_cost = cost
            best = data
    return _data_to_bits(best)
