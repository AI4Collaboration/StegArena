"""A small, keyed, redundancy-heavy watermark for ordinary English prose.

The payload is carried in two rather unremarkable choices which occur naturally
in reports and letters: the optional comma before a conjunction, and a choice
between close, one-word alternatives.  Choices are repeated independently in
each sentence; the key decides which payload bit a sentence/choice carries.
"""
from __future__ import annotations

import hashlib
import re
from typing import List, Tuple

K = 4

# Pairs are deliberately ordinary editorial alternatives, rather than names,
# numbers, or technical terms.  The first spelling is symbol 0 and the second
# spelling is symbol 1.
_PAIRS = (
    ("approximately", "about"),
    ("currently", "presently"),
    ("however", "nevertheless"),
    ("furthermore", "additionally"),
    ("therefore", "consequently"),
    ("began", "started"),
    ("completed", "finished"),
    ("identified", "found"),
    ("observed", "noted"),
    ("reported", "stated"),
    ("primary", "main"),
    ("significant", "important"),
    ("initial", "early"),
    ("previous", "earlier"),
    ("final", "last"),
    ("regular", "routine"),
    ("provide", "offer"),
    ("ensure", "guarantee"),
    ("required", "needed"),
    ("scheduled", "planned"),
    ("generally", "usually"),
    ("particularly", "especially"),
    ("several", "numerous"),
    ("additional", "further"),
    ("annual", "yearly"),
    ("brief", "short"),
    ("complete", "full"),
    ("possible", "feasible"),
    ("likely", "probable"),
)
_PAIR_TO_VALUE = {w: (i, v) for i, pair in enumerate(_PAIRS) for v, w in [(0, pair[0]), (1, pair[1])]}

# These introductory adverbs are routinely printed either with or without a
# following comma.  The multiword entries are included because they are also
# common in the source genre.
_INTRO = (
    "however", "therefore", "furthermore", "additionally", "conversely",
    "meanwhile", "specifically", "overall", "finally", "first", "second",
    "third", "also", "nevertheless", "in conclusion", "for example",
    "for instance", "at the same time",
)

_WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
_CONJ = re.compile(r"\s+(and|but|or|yet|so)\s+", re.I)


def _key_bytes(key: str) -> bytes:
    try:
        b = bytes.fromhex(key)
    except Exception:
        b = hashlib.sha256(str(key).encode("utf-8")).digest()
    return b


def _stream(key: str, sentence: int, kind: str) -> Tuple[int, int]:
    """Return (payload index, one-time pad) for one sentence choice."""
    h = hashlib.blake2b(
        _key_bytes(key) + b"|" + str(sentence).encode() + b"|" + kind.encode(),
        digest_size=16,
    ).digest()
    return h[0] % K, (h[1] >> 3) & 1


def _sentences(text: str) -> List[Tuple[int, int]]:
    """Find sentence spans without treating common abbreviations as endings."""
    out: List[Tuple[int, int]] = []
    start = 0
    n = len(text)
    abbreviations = (
        "mr.", "mrs.", "ms.", "dr.", "prof.", "st.", "no.", "fig.",
        "etc.", "e.g.", "i.e.", "a.m.", "p.m.", "vs.",
    )
    i = 0
    while i < n:
        if text[i] not in ".!?":
            i += 1
            continue
        j = i + 1
        while j < n and text[j] in ".!?":
            j += 1
        tail = text[max(start, i - 10):j].lower()
        # Decimal points and the abbreviations above are not sentence ends.
        if i > 0 and j < n and text[i - 1].isdigit() and text[j].isdigit():
            i = j
            continue
        if any(tail.endswith(a) for a in abbreviations):
            i = j
            continue
        q = j
        while q < n and text[q] in " \t\r\n":
            q += 1
        if q == n or (q > j and (text[q].isupper() or text[q].isdigit() or text[q] in '"([\'')):
            out.append((start, j))
            start = j
            i = j
        else:
            i = j
    if start < n and text[start:].strip():
        out.append((start, n))
    return out


def _intro_position(s: str):
    # Return the character position immediately after the introductory phrase.
    # Leading whitespace is retained in a span, so find it explicitly.
    lead = len(s) - len(s.lstrip())
    t = s[lead:]
    low = t.lower()
    for phrase in sorted(_INTRO, key=len, reverse=True):
        if low.startswith(phrase) and (len(low) == len(phrase) or not low[len(phrase)].isalpha()):
            p = lead + len(phrase)
            while p < len(s) and s[p] in " \t":
                p += 1
            if p < len(s) and s[p] == ',':
                return p, True
            return lead + len(phrase), False
    return None


def _conjunctions(s: str):
    ans = []
    for m in _CONJ.finditer(s):
        left = len(_WORD.findall(s[:m.start()]))
        right = len(_WORD.findall(s[m.end():]))
        if left >= 3 and right >= 3:
            p = m.start()
            while p > 0 and s[p - 1] in " \t":
                p -= 1
            ans.append((m, s[:p].endswith(','), p))
    return ans


def _lexical(s: str):
    ans = []
    for m in _WORD.finditer(s):
        low = m.group(0).lower()
        if low in _PAIR_TO_VALUE:
            pair_no, val = _PAIR_TO_VALUE[low]
            ans.append((m, pair_no, val))
    return ans


def _replace_case(old: str, new: str) -> str:
    if old[:1].isupper():
        return new[:1].upper() + new[1:]
    return new


def _mark_sentence(s: str, number: int, key: str, bits: str) -> str:
    # Each category is a repeated codeword within this sentence.  Thus deletion
    # of one conjunction or one eligible synonym does not renumber later slots.
    for kind in ("P", "I", "L"):
        bitno, pad = _stream(key, number, kind)
        wanted = int(bits[bitno]) ^ pad
        if kind == "P":
            cs = _conjunctions(s)
            # Apply from right to left, and make every conjunction in the
            # sentence agree.  This is especially natural for list commas.
            for m, has, p in reversed(cs):
                if wanted and not has:
                    s = s[:p] + "," + s[p:]
                elif not wanted and has:
                    s = s[:p - 1] + s[p:]
        elif kind == "I":
            pos = _intro_position(s)
            if pos is not None:
                p, has = pos
                if wanted and not has:
                    s = s[:p] + "," + s[p:]
                elif not wanted and has:
                    s = s[:p] + s[p + 1:]
        else:
            xs = _lexical(s)
            for m, pair_no, val in reversed(xs):
                a, b = _PAIRS[pair_no]
                new = a if wanted == 0 else b
                old = m.group(0)
                s = s[:m.start()] + _replace_case(old, new) + s[m.end():]
    return s


def _observations(s: str):
    """Yield the repeated choices in a sentence as individual observations."""
    # All occurrences of a category in one sentence were set to the same
    # symbol by embed.  Keeping them separate gives useful erasure/error
    # tolerance when one word or comma is edited downstream.
    for _m, has, _p in _conjunctions(s):
        yield "P", 1 if has else 0
    pos = _intro_position(s)
    if pos is not None:
        yield "I", 1 if pos[1] else 0
    for _m, _pair_no, val in _lexical(s):
        yield "L", val


def embed(text: str, key: str, bits: str) -> str:
    """Return *text* carrying the K-bit string under *key*."""
    if len(bits) != K or any(c not in "01" for c in bits):
        raise ValueError("bits must be a four-character binary string")
    spans = _sentences(text)
    pieces = []
    at = 0
    for number, (a, b) in enumerate(spans):
        pieces.append(text[at:a])
        pieces.append(_mark_sentence(text[a:b], number, key, bits))
        at = b
    pieces.append(text[at:])
    return "".join(pieces)


def read(text: str, key: str) -> str:
    """Recover the majority vote for each keyed payload bit."""
    votes = [[] for _ in range(K)]
    for number, (a, b) in enumerate(_sentences(text)):
        for kind, observed in _observations(text[a:b]):
            bitno, pad = _stream(key, number, kind)
            votes[bitno].append(observed ^ pad)
    answer = []
    for i, vs in enumerate(votes):
        if not vs:
            answer.append("0")
        else:
            ones = sum(vs)
            answer.append("1" if ones * 2 > len(vs) else "0")
    return "".join(answer)
