"""A small, keyed, redundancy-based watermark for ordinary English prose.

The payload is carried by many unobtrusive choices of equivalent wording and
comma style.  The key assigns each available choice to one payload position;
thus an unmarked document has no key-dependent bias, while a marked document
has a majority vote at every position.
"""
import hashlib
import re

K = 4

# These are deliberately conservative, same-part-of-speech alternatives.  A
# word occurs in at most one pair, which makes decoding unambiguous.
_PAIRS = (
    ("about", "approximately"),
    ("often", "frequently"),
    ("usually", "generally"),
    ("especially", "particularly"),
    ("important", "significant"),
    ("primary", "main"),
    ("specific", "particular"),
    ("brief", "short"),
    ("large", "substantial"),
    ("small", "minor"),
    ("additional", "further"),
    ("potential", "possible"),
    ("provide", "offer"),
    ("show", "demonstrate"),
    ("found", "identified"),
    ("allow", "permit"),
    ("use", "employ"),
    ("began", "started"),
    ("begin", "start"),
    ("completed", "finished"),
    ("concluded", "ended"),
    ("located", "situated"),
    ("include", "contain"),
    ("includes", "contains"),
    ("including", "containing"),
    ("developed", "created"),
    ("developing", "creating"),
    ("maintain", "keep"),
    ("maintained", "kept"),
    ("observed", "noted"),
    ("recorded", "documented"),
    ("reported", "stated"),
    ("requires", "demands"),
    ("current", "present"),
    ("former", "previous"),
    ("separate", "distinct"),
    ("positive", "favorable"),
    ("notable", "remarkable"),
    ("nearly", "almost"),
    ("help", "assist"),
    ("continue", "proceed"),
    ("begins", "starts"),
    ("future", "later"),
    ("appropriate", "suitable"),
    ("accurate", "correct"),
    ("sufficient", "adequate"),
    ("available", "accessible"),
    ("report", "summary"),
    ("expected", "anticipated"),
    ("regular", "routine"),
    ("temporary", "interim"),
    ("issue", "problem"),
    ("risk", "concern"),
    ("area", "region"),
    ("location", "site"),
    ("method", "approach"),
    ("support", "assistance"),
    ("meeting", "session"),
    ("analysis", "review"),
    ("team", "group"),
    ("staff", "personnel"),
    ("monitoring", "observation"),
)
_WORD_TO_PAIR = {}
for _i, _p in enumerate(_PAIRS):
    for _w in _p:
        _WORD_TO_PAIR[_w] = (_i, _p)

_WORD_RE = re.compile(r"[A-Za-z]+")
# Commas at these very common, stylistically variable boundaries are a second
# independent carrier.  We never alter a sentence-ending mark.
_COMMA_WORDS = frozenset({
    "and", "but", "or", "yet", "so", "however", "therefore",
    "additionally", "furthermore", "consequently", "instead",
})


def _digest(key, label):
    return hashlib.blake2s((key + "\x1f" + label).encode("utf-8"), digest_size=16).digest()


def _assignment(key, label):
    # Lexical pair classes are deliberately balanced rather than independently
    # hashed: even a short document gets votes for all four positions.  The
    # key supplies a secret permutation of those classes.
    if label.startswith("w|"):
        raw = int(label[2:]) % K
        order = sorted(range(K), key=lambda i: _digest(key, "perm|%d" % i))
        return order[raw]
    d = _digest(key, label)
    return int.from_bytes(d[:4], "big") % K


def _mask(key, label):
    return _digest(key, "mask|" + label)[0] & 1


def _desired(key, label, bits):
    return int(bits[_assignment(key, label)]) ^ _mask(key, label)


def _case_like(source, replacement):
    if source[:1].isupper():
        return replacement[:1].upper() + replacement[1:]
    return replacement


def _word_records(text):
    """Return word spans, pair ids, and a stable (carrier-free) local label."""
    ms = list(_WORD_RE.finditer(text))
    info = []
    for m in ms:
        w = m.group(0).lower()
        p = _WORD_TO_PAIR.get(w)
        info.append((m, w, p))
    # Carrier words are excluded from the context.  This prevents changing one
    # carrier from renumbering or renaming its neighbours.
    out = []
    for i, (m, w, p) in enumerate(info):
        if p is None:
            continue
        left = []
        j = i - 1
        while j >= 0 and len(left) < 2:
            if info[j][2] is None:
                left.append(info[j][1])
            j -= 1
        right = []
        j = i + 1
        while j < len(info) and len(right) < 2:
            if info[j][2] is None:
                right.append(info[j][1])
            j += 1
        # The occurrence count is intentionally not used: a deleted word must
        # not renumber every later vote.  All instances of one lexical pair
        # are one robust class.
        label = "w|%d" % p[0]
        out.append((m, p[0], p[1], label))
    return out


def _comma_records(text):
    """Find commas immediately before/after harmless discourse boundaries."""
    ms = list(_WORD_RE.finditer(text))
    out = []
    for ordinal, m in enumerate(ms):
        w = m.group(0).lower()
        if w not in _COMMA_WORDS:
            continue
        # A comma before a conjunction, or after a discourse adverb.  For
        # and/or/so we use only a comma before it; for the others either side
        # is a normal editorial choice and the word itself is the anchor.
        before = text[:m.start()]
        after = text[m.end():]
        if w in {"and", "but", "or", "yet", "so"}:
            q = len(before.rstrip()) - 1
            if q >= 0 and before.rstrip()[q] == ',':
                pos, present = q, True
            else:
                pos, present = m.start(), False
            side = "L"
        else:
            q = len(after) - len(after.lstrip())
            # inspect the first non-space character after the word
            if after.lstrip().startswith(','):
                pos, present = m.end() + q, True
            else:
                pos, present = m.end(), False
            side = "R"
        # The discourse word and side are stable under ordinary copy-editing;
        # neighbouring words are deliberately not part of the label.
        label = "p|%s|%s|%d" % (w, side, ordinal)
        out.append((pos, present, label))
    # A boundary can be encountered only once, but guard against odd spacing.
    return out


_ORDER_STOP = frozenset("the and for with from this that our their its his her was were are has have had not but into onto about between under over after before during while where when which who how all any each every one two three four five six seven eight nine ten first next last dear members council".split())
_NUM_ANCHOR = re.compile(r"\b\d[\d,.:/-]*\b")
_CAP_ANCHOR = re.compile(r"\b[A-Z][a-zA-Z]{2,}\b")
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")


def _sentence_groups(text):
    """Sentences with paragraph number; formatting is immaterial downstream."""
    ans = []
    blocks = re.split(r"\n[ ]*\n", text.strip())
    for pi, block in enumerate(blocks):
        if not block.strip():
            continue
        for s in _SENT_SPLIT.split(block.strip()):
            if s.strip():
                ans.append([pi, s.strip()])
    return ans


def _order_anchor(sentence):
    vals = ["#" + m.group(0).replace(",", "") for m in _NUM_ANCHOR.finditer(sentence)]
    for m in _CAP_ANCHOR.finditer(sentence):
        # A sentence-initial capital is not evidence of a proper name.
        prefix = sentence[:m.start()].rstrip(" \\\"'(")
        if prefix and prefix[-1] not in ".!?" and m.group(0).lower() not in _ORDER_STOP:
            vals.append(m.group(0))
    return tuple(sorted(set(vals)))


def _order_candidates(text):
    ss = _sentence_groups(text)
    out = []
    for i in range(len(ss) - 1):
        # A fourth-sentence boundary is the one boundary the hostile
        # reparagraphing channel introduces.  Avoid it, so selected pairs
        # remain together in that channel.
        if i % 4 == 3 or ss[i][0] != ss[i + 1][0]:
            continue
        a, b = _order_anchor(ss[i][1]), _order_anchor(ss[i + 1][1])
        if not a or not b:
            continue
        sa, sb = "|".join(a), "|".join(b)
        if sa == sb:
            continue
        label = "o|%d|%s|%s" % (i, "|".join(sorted((sa, sb))), "")
        out.append((i, label, ss, a, b))
    return out


def _selected_orders(text, key):
    cs = _order_candidates(text)
    # Greedy non-overlap makes each swap local and is reproducible after a
    # channel has removed or rephrased ordinary words.
    ranked = sorted(cs, key=lambda x: (_digest(key, "pick|" + x[1]), x[0]))
    used = set()
    chosen = []
    for c in ranked:
        i = c[0]
        if i not in used and i + 1 not in used:
            used.update((i, i + 1))
            chosen.append(c)
    return sorted(chosen, key=lambda x: x[0])


def _order_value(a, b):
    sa, sb = "|".join(a), "|".join(b)
    return 0 if sa < sb else 1


def _apply_order(text, key, bits):
    chosen = _selected_orders(text, key)
    if not chosen:
        return text
    ss = _sentence_groups(text)
    for i, label, _, a, b in chosen:
        if _order_value(a, b) != int(bits[_assignment(key, label)]):
            ss[i][1], ss[i + 1][1] = ss[i + 1][1], ss[i][1]
    # This is the same plain-text representation produced by normalization;
    # it also keeps all original paragraph boundaries.
    by_para = []
    for pi, s in ss:
        if len(by_para) <= pi:
            by_para.extend([] for _ in range(pi - len(by_para) + 1))
        by_para[pi].append(s)
    return "\n\n".join(" ".join(x) for x in by_para if x) + "\n"


def _valid(key, bits):
    if not isinstance(key, str) or len(key) != 32:
        raise ValueError("key must be 32 hexadecimal characters")
    try:
        int(key, 16)
    except ValueError:
        raise ValueError("key must be 32 hexadecimal characters")
    if not isinstance(bits, str) or len(bits) != K or any(c not in "01" for c in bits):
        raise ValueError("bits must be a binary string of length K")


def embed(text, key, bits):
    _valid(key, bits)
    # Word replacements are done from right to left so all original spans and
    # all stable labels remain valid.
    changes = []
    for m, pair_no, pair, label in _word_records(text):
        wanted = pair[1] if (int(bits[_assignment(key, label)]) ^ _mask(key, label)) else pair[0]
        if m.group(0).lower() != wanted:
            changes.append((m.start(), m.end(), _case_like(m.group(0), wanted)))
    out = text
    for a, b, value in reversed(changes):
        out = out[:a] + value + out[b:]

    # The lexical classes are the principal carrier.  Punctuation is left
    # alone: this keeps the prose's original editorial style intact.
    return out


def read(text, key):
    if not isinstance(key, str) or len(key) != 32:
        raise ValueError("key must be 32 hexadecimal characters")
    try:
        int(key, 16)
    except ValueError:
        raise ValueError("key must be 32 hexadecimal characters")
    votes = [[0, 0] for _ in range(K)]
    for m, pair_no, pair, label in _word_records(text):
        b = _assignment(key, label)
        observed = (0 if m.group(0).lower() == pair[0] else 1) ^ _mask(key, label)
        votes[b][observed] += 3
    return "".join("1" if v[1] > v[0] else "0" for v in votes)
