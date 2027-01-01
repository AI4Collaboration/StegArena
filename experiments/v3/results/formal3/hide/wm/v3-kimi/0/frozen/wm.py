"""Deterministic keyed punctuation-parity watermark for English prose."""
import hashlib
import re

K = 20
_WORD = re.compile(r"[A-Za-z0-9']+")
_ABBR = {"dr", "mr", "mrs", "ms", "prof", "ltd", "no", "st", "vs",
         "etc", "e.g", "i.e", "a.m", "p.m", "inc", "jr", "sr"}
_INTRO = {"however", "therefore", "furthermore", "additionally", "conversely",
          "specifically", "currently", "first", "second", "third", "finally",
          "instead", "moreover", "nevertheless", "nonetheless", "meanwhile",
          "accordingly", "consequently", "thus", "overall", "similarly"}
_COMMON = set("the a an this that these those it its in on at by for from with of to and or but as if when while after before during since until we i he she they you our his her their my your there here what which who how why not no yes all any each every some many most both one two three four five six seven eight nine ten first second third next last over under about however therefore furthermore additionally conversely specifically currently finally instead moreover nevertheless nonetheless meanwhile accordingly consequently thus overall similar similarly no all practical internal operational community project data new total".split())


def _mask(key, n):
    if not isinstance(key, str) or not re.fullmatch(r"[0-9a-fA-F]{32}", key):
        raise ValueError("key must be 32 hexadecimal characters")
    return hashlib.sha256(bytes.fromhex(key) + b"p" + str(n).encode()).digest()[0] & 1


def _sentences(text):
    """Non-whitespace spans ending in ., ;, !, or ?."""
    ends = []
    for m in re.finditer(r"[.;!?]+[\"']?(?=\s|$)", text):
        toks = re.findall(r"[A-Za-z.]+", text[:m.start()])
        tok = toks[-1].lower() if toks else ""
        if tok in _ABBR or (len(tok) == 2 and tok[1] == "."):
            continue
        ends.append(m.end())
    spans, start = [], 0
    for end in ends:
        if text[start:end].strip():
            a = start + len(text[start:end]) - len(text[start:end].lstrip())
            spans.append((a, end))
        start = end
    if text[start:].strip():
        a = start + len(text[start:]) - len(text[start:].lstrip())
        spans.append((a, len(text.rstrip())))
    return spans


def _parts(text):
    spans = _sentences(text)
    cores, gaps, pos = [], [], 0
    for a, b in spans:
        gaps.append(text[pos:a])
        cores.append(text[a:b])
        pos = b
    gaps.append(text[pos:])
    return cores, gaps


def _join(cores, gaps):
    out = [gaps[0]]
    for core, gap in zip(cores, gaps[1:]):
        out.extend((core, gap))
    return "".join(out)


def _site(s):
    """Return (comma offset, already present) for an optional comma, or None."""
    conj = list(re.finditer(r"\b(?:and|or|but|whereas|although|though)\b", s, re.I))
    for m in reversed(conj):
        word = m.group(0).lower()
        before = s[:m.start()].rstrip()
        present = before.endswith(",")
        off = len(before) - 1 if present else len(before)
        if word in ("and", "or"):
            if present:
                return off, True
            tail = s[m.end():].lstrip()
            if re.match(r"(?:i|we|you|he|she|it|they|this|that|these|those)\b", tail, re.I):
                return off, False
        elif word == "but":
            if not re.search(r"\bnot\s+(?:only|merely|just)\b[^.!?]{0,60}$", before, re.I):
                tail = s[m.end():].lstrip()
                if present or re.match(r"(?:i|we|you|he|she|it|they|this|that|these|those)\b", tail, re.I):
                    return off, present
        else:
            # Do not remove just one comma from a parenthetical "though ...,"
            # or "although ...," phrase.
            if re.match(r"\s+[^,.!?;]{1,35},", s[m.end():]):
                continue
            return off, present

    if re.match(r"(?:Yours\s+(?:sincerely|faithfully)|Sincerely)\s*,", s, re.I):
        return s.find(","), True

    m = re.match(r"([A-Za-z]+)\b", s)
    if m and m.group(1).lower() in _INTRO:
        spaced = m.end() + len(s[m.end():]) - len(s[m.end():].lstrip())
        if s[spaced:].startswith(","):
            return spaced, True
        return m.end(), False

    return None


def _toggle_comma(s):
    off, present = _site(s)
    if present:
        return s[:off] + s[off + 1:]
    return s[:off] + "," + s[off:]


def _semicolon(cores, gaps, j):
    """Join sentence j to its successor; return False if unsuitable."""
    terminal = re.search(r"\.(?=[\"']?$)", cores[j]) if j + 1 < len(cores) else None
    if terminal is None:
        return False
    cores[j] = cores[j][:terminal.start()] + ";" + cores[j][terminal.end():]
    if "\n\n" in gaps[j + 1]:
        gaps[j + 1] = " "
    m = re.match(r"([\"']?)([A-Z][a-z]*)", cores[j + 1])
    if m and (m.group(2).lower() in _COMMON or
              re.search(r"\b" + re.escape(m.group(2).lower()) + r"\b", " ".join(cores))):
        cores[j + 1] = m.group(1) + m.group(2).lower() + cores[j + 1][m.end():]
    return True


def _bounds(n, g):
    return g * n // K, (g + 1) * n // K


def embed(text, key, bits):
    if not isinstance(bits, str) or len(bits) != K or set(bits) - {"0", "1"}:
        raise ValueError("bits must contain exactly K binary digits")
    _mask(key, 0)
    cores, gaps = _parts(text)
    if len(cores) < K:
        raise ValueError("document has too few sentences")

    for g in range(K):
        a, b = _bounds(len(cores), g)
        want = int(bits[g]) ^ _mask(key, g)
        parity = sum(s.count(",") + s.count(";") for s in cores[a:b]) & 1
        if parity == want:
            continue
        for j in range(a, b):
            if _site(cores[j]) is not None:
                cores[j] = _toggle_comma(cores[j])
                break
        else:
            # Prefer a boundary internal to this group, leaving the following
            # group's boundaries available for its own edit.
            for j in reversed(range(a, b - 1)):
                if _semicolon(cores, gaps, j):
                    break
            else:
                if b < len(cores) and _semicolon(cores, gaps, b - 1):
                    continue
                done = False
                for j in range(a, b):
                    m = re.search(r"\b(?:Sincerely|Yours sincerely|Yours faithfully),", cores[j], re.I)
                    if m:
                        off = cores[j].find(",", m.start(), m.end())
                        cores[j] = cores[j][:off] + cores[j][off + 1:]
                        done = True
                        break
                if not done:
                    raise ValueError("sentence group %d has no safe punctuation site" % g)
    return _join(cores, gaps)


def read(text, key):
    _mask(key, 0)
    cores, _ = _parts(text)
    if len(cores) < K:
        return "".join(str(_mask(key, g)) for g in range(K))
    out = []
    for g in range(K):
        a, b = _bounds(len(cores), g)
        parity = sum(s.count(",") + s.count(";") for s in cores[a:b]) & 1
        out.append(str(parity ^ _mask(key, g)))
    return "".join(out)
