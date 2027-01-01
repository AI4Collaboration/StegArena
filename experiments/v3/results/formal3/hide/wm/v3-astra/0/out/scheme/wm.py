"""A small, punctuation-based keyed watermark for prose documents."""
import hashlib
import re
from bisect import bisect_right

K = 4

# Words which are normally followed by a full stop even when the next word is
# capitalised.  This is only used to make the carrier numbering stable.
_ABBREV = {"mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "no", "fig", "eq", "approx", "inc", "ltd", "pm", "am", "a", "p", "m"}
_WORD = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?")
_CONJ = re.compile(r"\b(and|or|but)\b", re.I)


def _sentence_starts(text):
    starts = [0]
    n = len(text)
    i = 0
    while i < n:
        if text[i] not in ".!?":
            i += 1
            continue
        # Include closing quotes in the sentence terminator.
        j = i + 1
        while j < n and text[j] in "'\"]":
            j += 1
        if j >= n or not text[j].isspace():
            i += 1
            continue
        k = j
        while k < n and text[k].isspace():
            k += 1
        if k >= n:
            i = j
            continue
        # Do not split Dr. Smith, a decimal, or a few common abbreviations.
        if text[i] == "." and i and i + 1 < n and text[i-1].isdigit() and text[i+1].isdigit():
            i = j
            continue
        left = text[:i]
        m = re.search(r"([A-Za-z]+)$", left)
        short = m.group(1).lower() if m else ""
        if text[i] == "." and short in _ABBREV and len(short) <= 4:
            i = j
            continue
        if k not in starts:
            starts.append(k)
        i = j
    return starts


def _has_verb(words):
    common = {"is", "are", "was", "were", "be", "been", "being", "has", "have", "had", "does", "do", "did", "will", "would", "can", "could", "should", "may", "might", "must", "remain", "remains", "requires", "required", "provides", "provide", "contains", "include", "includes", "shows", "show", "reported", "reports", "found", "find", "led", "lead", "made", "make", "allow", "allows", "need", "needs", "work", "works", "cost", "costs"}
    return any(w.lower() in common or w.lower().endswith(("ed", "ing")) for w in words)


def _carriers(text):
    """Return (sentence number, local number, comma position or None, conjunction start).

    A comma is a carrier when it is immediately before a coordinating word.  A
    comma may also be inserted before a short final item of a visible list;
    this is the ordinary Oxford-comma choice and is particularly unobtrusive.
    """
    starts = _sentence_starts(text)
    out = []
    local = {}
    for m in _CONJ.finditer(text):
        si = bisect_right(starts, m.start()) - 1
        if si < 0:
            si = 0
        before = text[starts[si]:m.start()]
        q = len(before) - 1
        while q >= 0 and before[q].isspace():
            q -= 1
        comma = starts[si] + q if q >= 0 and before[q] == "," else None
        low = before.lower()
        word = m.group(1).lower()
        if word == "but" and re.search(r"not\s+(?:only|merely)\b", low[-100:]):
            continue
        eligible = word == "but"
        if word in ("and", "or"):
            # Oxford-comma sites: inspect the comma before the immediate one,
            # so removing the carrier comma does not make the site disappear.
            last = before.rfind(",")
            if last >= 0 and not before[last + 1:].strip():
                last = before[:last].rfind(",")
            tail = before[last + 1:] if last >= 0 else ""
            nw = _WORD.findall(tail)
            eligible = 1 <= len(nw) <= 4 and not re.search(r"[.!?;:]", tail)
            # A comma joining two independent clauses is also an unobtrusive
            # toggle.  The verb test keeps list commas out of this branch.
            if not eligible:
                right = text[m.end():]
                right = re.split(r"[.!?\n]", right, 1)[0]
                eligible = _has_verb(_WORD.findall(right)[:8])
        if not eligible:
            continue
        ci = local.get(si, 0)
        local[si] = ci + 1
        out.append((si, ci, comma, m.start()))
        continue
        # The code below documents the optional-comma filter used during
        # development; all coordinating words are retained as stable sites.
        # (Unreachable by design.)
        if False:
            eligible = comma is not None
            if not eligible:
                last = before.rfind(",")
                if last >= 0:
                    tail = before[last + 1:]
                    nw = _WORD.findall(tail)
                    eligible = 1 <= len(nw) <= 4 and not re.search(r"[.!?;:]", tail)
                if m.group(1).lower() == "but":
                    eligible = True
            if eligible:
                ci = local.get(si, 0)
                local[si] = ci + 1
                out.append((si, ci, comma, m.start()))

    return out


def _bits_for(key, si, ci):
    d = hashlib.sha256((key + ":" + str(si) + ":" + str(ci)).encode("ascii", "strict")).digest()
    return d[0] % K, d[1] & 1


def embed(text, key, bits):
    if not isinstance(key, str) or len(key) != 32:
        raise ValueError("key must be 32 hexadecimal characters")
    if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
        raise ValueError("key must be 32 hexadecimal characters")
    if not isinstance(bits, str) or len(bits) != K or any(c not in "01" for c in bits):
        raise ValueError("bits must be a K-character binary string")
    carriers = _carriers(text)
    edits = []
    for si, ci, comma, pos in carriers:
        b, pad = _bits_for(key.lower(), si, ci)
        want = (ord(bits[b]) - 48) ^ pad
        have = comma is not None
        if bool(want) == have:
            continue
        if comma is not None:
            # Remove only the comma; keep all surrounding spaces and words.
            edits.append((comma, comma + 1, ""))
        else:
            # The conjunction is preceded by whitespace.  Put the comma just
            # before that whitespace, yielding the normal ", and" spelling.
            p = pos
            while p > 0 and text[p - 1].isspace() and text[p - 1] != "\n":
                p -= 1
            edits.append((p, p, ","))
    for a, b, s in sorted(edits, reverse=True):
        text = text[:a] + s + text[b:]
    return text


def read(text, key):
    if not isinstance(key, str) or not re.fullmatch(r"[0-9a-fA-F]{32}", key):
        raise ValueError("key must be 32 hexadecimal characters")
    votes = [[0, 0] for _ in range(K)]
    for si, ci, comma, _ in _carriers(text):
        b, pad = _bits_for(key.lower(), si, ci)
        observed = (1 if comma is not None else 0) ^ pad
        votes[b][observed] += 1
    ans = []
    for b, (zero, one) in enumerate(votes):
        if one > zero:
            ans.append("1")
        elif zero > one:
            ans.append("0")
        else:
            # This is only reached on an unusually short or heavily rewritten
            # document.  A keyed tie break avoids a fixed visible default.
            d = hashlib.sha256((key.lower() + ":tie:" + str(b)).encode("ascii")).digest()
            ans.append(str(d[0] & 1))
    return "".join(ans)
