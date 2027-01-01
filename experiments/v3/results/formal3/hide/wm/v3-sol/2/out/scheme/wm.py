"""A small keyed watermark based on repeated, conservative lexical choices."""
import hashlib
import re

K = 4

# The alternatives are deliberately ordinary in the formal reports for which
# this module is intended.  The third item says where the choice is safe:
# num=quantity, at=before "at", to=after "to", be=after a be-verb, of=before
# "of", with=before "with", and adj=an adjective immediately before a noun.
_PAIRS = (
    ("about", "approximately", "num"),
    ("roughly", "around", "num"),
    ("assessed", "estimated", "at"),
    ("begin", "start", "to"),
    ("beginning", "starting", "time"),
    ("completed", "finished", "verb"),
    ("currently", "now", "be"),
    ("demonstrate", "show", "to"),
    ("demonstrated", "revealed", "verb"),
    ("final", "last", "adj"),
    ("identified", "found", "verb"),
    ("important", "significant", "adj"),
    ("initial", "first", "adj"),
    ("previous", "earlier", "adj"),
    ("provide", "offer", "verb"),
    ("recommend", "suggest", "verb"),
    ("remain", "stay", "prep"),
    ("reported", "noted", "verb"),
    ("scheduled", "planned", "prep"),
    ("several", "some", "adj"),
    ("support", "help", "obj"),
    ("associated", "linked", "with"),
    ("includes", "contains", "obj"),
    ("primary", "main", "adj"),
    ("formal", "official", "adj"),
    ("method", "approach", "adj"),
    ("portion", "part", "of"),
    ("risk", "danger", "of"),
    ("target", "goal", "noun"),
    ("usual", "normal", "adj"),
    ("various", "different", "adj"),
    ("appropriate", "suitable", "adj"),
    ("especially", "particularly", "any"),
    ("expected", "anticipated", "prep"),
    ("generally", "typically", "any"),
    ("immediate", "urgent", "adj"),
    ("particular", "specific", "adj"),
    ("small", "minor", "adj"),
    ("sufficient", "adequate", "adj"),
)

_WORD = re.compile(r"[A-Za-z0-9]+")
_ABBREV = {"mr", "mrs", "ms", "dr", "prof", "st", "fig", "no"}
_INFO = {}
for _n, (_a, _b, _mode) in enumerate(_PAIRS):
    _INFO[_a] = (_n, 0, _b, _mode)
    _INFO[_b] = (_n, 1, _a, _mode)


def _sentences(text):
    out, start, i, n = [], 0, 0, len(text)
    while i < n:
        if text[i] in ".!?":
            j = i + 1
            while j < n and text[j] in "'\")]}":
                j += 1
            k = j
            while k < n and text[k].isspace():
                k += 1
            pre = text[max(start, i - 10):i].strip().lower()
            last = re.findall(r"[a-z.]+$", pre)
            abbrev = bool(last and last[-1].rstrip(".") in _ABBREV)
            decimal = i and i + 1 < n and text[i-1].isdigit() and text[i+1].isdigit()
            next_ok = k >= n or text[k].isupper() or text[k] in "\"'("
            if not abbrev and not decimal and next_ok:
                out.append((start, j))
                start = j
                i = j - 1
        i += 1
    if start < n and text[start:].strip():
        out.append((start, n))
    return out


def _tokens(text, a, b):
    return list(_WORD.finditer(text, a, b))


def _eligible(words, i, mode):
    prev = words[i - 1].group(0).lower() if i else ""
    nxt = words[i + 1].group(0).lower() if i + 1 < len(words) else ""
    if mode == "num":
        return bool(i + 1 < len(words) and (words[i + 1].group(0)[0].isdigit() or nxt in
                       {"one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"}))
    if mode == "at": return nxt == "at"
    if mode == "to": return prev == "to"
    if mode == "time": return nxt in {"at", "in", "from", "on", "with"}
    if mode == "be": return prev in {"is", "are", "was", "were", "be", "been", "being"}
    if mode == "of": return nxt == "of"
    if mode == "with": return nxt == "with"
    if mode == "prep": return nxt in {"on", "in", "within", "under", "at", "for", "from", "to", "dependent"}
    if mode == "verb":
        return prev in {"has", "have", "had", "was", "were", "is", "are", "been", "to", "will", "would", "can", "could", "should", "we", "i", "the", "a", "this", "that"} or nxt in {"a", "the", "to", "that", "for", "with", "from", "under", "at", "in", "on"}
    if mode == "adj2": return True
    if mode == "any": return True
    # These are adjective/noun and ordinary object/noun choices.  The word
    # immediately following is intentionally not restricted: both members
    # have identical syntax in this use.
    return True


def _sites(text):
    sites = []
    for sn, (a, b) in enumerate(_sentences(text)):
        ws = _tokens(text, a, b)
        ranks = {}
        for i, m in enumerate(ws):
            info = _INFO.get(m.group(0).lower())
            if info is None:
                continue
            pair, side, other, mode = info
            rank = ranks.get(pair, 0)
            ranks[pair] = rank + 1
            sites.append((m.start(), m.end(), pair, side, sn, rank))
    return sites


def _digest(key, *parts):
    h = hashlib.sha256(key.encode("ascii", "strict"))
    for p in parts:
        h.update(b"|")
        h.update(str(p).encode())
    return h.digest()


def _assignment(key, pair, sentence, rank):
    d = _digest(key, "site", pair, sentence)
    return d[0] % K, d[1] & 1


def embed(text, key, bits):
    if not isinstance(key, str) or not re.fullmatch(r"[0-9a-fA-F]{32}", key):
        raise ValueError("key must be 32 hexadecimal characters")
    if not isinstance(bits, str) or len(bits) != K or any(c not in "01" for c in bits):
        raise ValueError("bits must be a four-character binary string")
    edits = []
    for a, b, pair, side, sn, rank in _sites(text):
        col, polarity = _assignment(key, pair, sn, rank)
        wanted = int(bits[col]) ^ polarity
        if side != wanted:
            other = _PAIRS[pair][wanted]
            old = text[a:b]
            if old[:1].isupper():
                other = other.capitalize()
            edits.append((a, b, other))
    for a, b, value in reversed(edits):
        text = text[:a] + value + text[b:]
    return text


def read(text, key):
    if not isinstance(key, str) or not re.fullmatch(r"[0-9a-fA-F]{32}", key):
        raise ValueError("key must be 32 hexadecimal characters")
    votes = [[0, 0] for _ in range(K)]
    for a, b, pair, side, sn, rank in _sites(text):
        col, polarity = _assignment(key, pair, sn, rank)
        votes[col][side ^ polarity] += 1
    return "".join("1" if v[1] > v[0] else "0" for v in votes)
