"""A keyed, redundant lexical watermark using only the Python standard library."""
import hashlib
import re

K = 8

# Each row is a pair of interchangeable forms.  Explicit inflections avoid any
# stemming or grammar guesses.  The two columns are the two symbol values.
_PAIRS = [
    ("many", "numerous"), ("important", "significant"),
    ("main", "primary"), ("initial", "first"),
    ("next", "following"),
    ("additional", "further"), ("require", "need"),
    ("requires", "needs"), ("required", "needed"),
    ("provide", "supply"), ("provides", "supplies"),
    ("using", "utilizing"), ("show", "demonstrate"),
    ("shows", "demonstrates"),
    ("begin", "start"), ("began", "started"),
    ("nearly", "almost"), ("approximately", "roughly"),
    ("sufficient", "adequate"), ("appropriate", "suitable"),
    ("difficult", "challenging"), ("rapid", "quick"),
    ("specific", "particular"), ("whole", "entire"),
    ("different", "distinct"), ("critical", "crucial"),
    ("necessary", "essential"), ("accurate", "precise"),
    ("detailed", "thorough"), ("brief", "short"),
    ("include", "contain"),
    ("includes", "contains"), ("reduce", "lower"),
    ("reduced", "lowered"), ("improve", "enhance"),
    ("discuss", "review"), ("conduct", "perform"),
    ("indicate", "suggest"), ("indicates", "suggests"),
    ("currently", "presently"), ("often", "frequently"),
    ("generally", "usually"), ("mainly", "primarily"),
    ("soon", "shortly"),
    ("immediately", "promptly"), ("however", "nevertheless"),
    ("therefore", "thus"), ("although", "though"),
    ("could", "might"), ("obtain", "acquire"),
    ("observed", "seen"), ("observe", "view"),
    ("purpose", "goal"), ("results", "findings"),
    ("issue", "problem"), ("costs", "expenses"),
    ("staff", "personnel"), ("building", "facility"),
    ("project", "initiative"), ("plan", "proposal"),
    ("method", "approach"), ("students", "pupils"),
    ("team", "group"), ("area", "zone"), ("areas", "zones"),
    ("site", "location"), ("formal", "official"),
    ("economic", "financial"), ("actual", "real"),
    ("several", "multiple"),
    ("various", "diverse"), ("strong", "robust"),
    ("consistent", "steady"),
    ("constant", "continuous"), ("modest", "limited"),
    ("minor", "slight"), ("small", "little"), ("major", "substantial"),
    ("maximum", "highest"), ("minimum", "lowest"),
    ("mandatory", "compulsory"), ("available", "accessible"),
    ("completed", "finished"), ("recommend", "propose"),
    ("recommended", "suggested"), ("confirm", "verify"),
    ("confirmed", "verified"), ("assess", "evaluate"),
    ("assessed", "evaluated"), ("examine", "inspect"),
    ("examined", "inspected"), ("retains", "keeps"),
    ("retained", "kept"), ("allow", "permit"),
    ("allows", "permits"), ("prevent", "avoid"),
    ("choose", "select"), ("created", "established"),
    ("organized", "arranged"), ("achieve", "reach"),
    ("achieved", "reached"), ("exceeds", "surpasses"),
    ("exceeded", "surpassed"), ("residents", "inhabitants"),
    ("volunteers", "helpers"), ("teachers", "educators"),
    ("equipment", "apparatus"), ("noise", "sound"),
    ("summaries", "overviews"),
    ("survey", "study"), ("surveys", "studies"),
    ("analysis", "evaluation"), ("measurements", "readings"),
    ("condition", "state"), ("operation", "use"),
    ("reliability", "dependability"), ("failure", "breakdown"),
    ("interruption", "disruption"), ("scheduled", "planned"),
    ("expected", "anticipated"), ("considerable", "sizeable"),
    ("serious", "severe"), ("unsafe", "dangerous"),
    ("useful", "valuable"), ("complex", "complicated"),
    ("annual", "yearly"), ("nearby", "neighbouring"),
    ("adjacent", "adjoining"), ("electrical", "electric"),
    ("provisional", "tentative"),
    ("careful", "meticulous"), ("urgent", "immediate"),
    ("occasional", "intermittent"), ("persistent", "continual"),
    ("especially", "particularly"), ("exactly", "precisely"),
    ("clearly", "evidently"), ("recently", "lately"),
    ("relatively", "comparatively"), ("throughout", "during"),
    ("while", "whilst"),
    ("but", "yet"),
]
_WORD = {w: (gi, side) for gi, pair in enumerate(_PAIRS) for side, w in enumerate(pair)}
_ABBR = {"mr", "mrs", "ms", "dr", "prof", "st", "vs", "etc", "e.g", "i.e",
         "no", "fig", "approx", "a.m", "p.m"}
_TOKEN = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def _digest(key, label=""):
    return hashlib.sha256((key.strip().lower() + ":" + label).encode("ascii")).digest()


def _sentences(text):
    """Split on sentence punctuation, retaining the exact sentence strings."""
    cuts = []
    for m in re.finditer(r"[.!?]+(?:[\"')\]]+)?(?=\s|$)", text):
        end = m.end()
        before = text[:m.start()]
        if text[m.start()] == ".":
            w = re.search(r"([A-Za-z]+(?:\.[A-Za-z]+)?|\d+(?:\.\d+)?)$", before)
            if w:
                token = w.group(1)
                rest = text[m.end():]
                if (token.lower() in _ABBR or len(token) == 1 or
                        (token[0].isdigit() and re.match(r"\s*\d", rest))):
                    continue
        cuts.append(end)
    stripped_end = len(text.rstrip())
    if not cuts or cuts[-1] < stripped_end:
        cuts.append(stripped_end)
    out, start = [], 0
    for end in cuts:
        sentence = text[start:end].strip()
        if sentence:
            out.append(sentence)
        start = end
    return out


def _params(key):
    d = _digest(key)
    offset = d[0] % K
    perm = list(range(K))
    for i in range(K - 1, 0, -1):
        j = int.from_bytes(_digest(key, "perm%d" % i), "big") % (i + 1)
        perm[i], perm[j] = perm[j], perm[i]
    return offset, perm


def _bit_index(key, sentence_index):
    offset, perm = _params(key)
    return perm[(sentence_index + offset) % K]


def _polarity(key, sentence_index, group):
    return _digest(key, "p:%d:%d" % (sentence_index, group))[0] & 1


def _eligible(sentence, match):
    """Exclude names, sentence openings, and parts of hyphenated compounds."""
    word = match.group(0)
    if not word.islower():
        return False
    a, b = match.span()
    return not ((a and sentence[a - 1] == "-") or
                (b < len(sentence) and sentence[b] == "-"))


def embed(text, key, bits):
    if len(bits) != K or any(c not in "01" for c in bits):
        raise ValueError("bits must contain exactly K binary digits")
    if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
        raise ValueError("key must contain 32 hexadecimal characters")
    ss = _sentences(text)
    rebuilt, pos = [], 0
    for si, sentence in enumerate(ss):
        at = text.find(sentence, pos)
        if at < 0:
            raise ValueError("could not parse document sentences")
        rebuilt.append(text[pos:at])
        bi = _bit_index(key, si)
        wanted = int(bits[bi])
        last = 0
        changed = []
        for m in _TOKEN.finditer(sentence):
            item = _WORD.get(m.group(0).lower())
            if not item or not _eligible(sentence, m):
                continue
            gi, side = item
            side = wanted ^ _polarity(key, si, gi)
            replacement = _PAIRS[gi][side]
            changed.extend((sentence[last:m.start()], replacement))
            last = m.end()
        changed.append(sentence[last:])
        rebuilt.append("".join(changed))
        pos = at + len(sentence)
    rebuilt.append(text[pos:])
    return "".join(rebuilt)


def read(text, key):
    if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
        raise ValueError("key must contain 32 hexadecimal characters")
    observed = []
    for sentence in _sentences(text):
        row = []
        for m in _TOKEN.finditer(sentence):
            item = _WORD.get(m.group(0).lower())
            if item and _eligible(sentence, m):
                row.append(item)
        observed.append(row)
    n = len(observed)
    if not n:
        return "".join(str(_digest(key, "empty%d" % i)[0] & 1) for i in range(K))

    # base[j][i] is the vote from observed sentence j when it corresponds to
    # original sentence i and that sentence's payload bit is zero.  A one simply
    # negates it.  Keeping the two possibilities makes exhaustive decoding cheap.
    base = []
    for row in observed:
        line = []
        for i in range(n):
            score = 0
            for gi, side in row:
                score += 1 if side == _polarity(key, i, gi) else -1
            line.append(score)
        base.append(line)

    # Align observed sentences monotonically to the original ordinal positions.
    # Skips accommodate a paraphraser splitting, merging, adding, or omitting a
    # sentence.  The penalty makes ordinary one-to-one alignment overwhelmingly
    # preferable unless the votes support a shift.
    skip = 6
    bit_positions = [_bit_index(key, i) for i in range(n)]
    best_score, best_bits, best_tie = None, None, None
    for value in range(1 << K):
        bits = format(value, "0%db" % K)
        previous = [-skip * i for i in range(n + 1)]
        for j in range(1, n + 1):
            current = [-skip * j] + [0] * n
            for i in range(1, n + 1):
                bi = bit_positions[i - 1]
                vote = base[j - 1][i - 1]
                if bits[bi] == "1":
                    vote = -vote
                current[i] = max(previous[i - 1] + vote,
                                 previous[i] - skip, current[i - 1] - skip)
            previous = current
        score = previous[n]
        tie = int.from_bytes(_digest(key, "candidate%d" % value), "big")
        if best_score is None or score > best_score or (score == best_score and tie > best_tie):
            best_score, best_bits, best_tie = score, bits, tie
    return best_bits
