"""A small keyed punctuation watermark for ordinary English prose."""
import hashlib
import re

# Four bits gives several independent sentence groups even in short reports.
K = 4

# These are words at which a comma is usually an acceptable stylistic choice.
# The first three provide most of the carriers; the others make the code less
# dependent on a particular author's use of coordinating conjunctions.
_CARRIERS = {
    "and", "or", "but", "yet", "so", "for",
    "including", "which", "while", "although", "where", "depending",
}
_WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
_ABBREV = {"dr", "mr", "mrs", "ms", "prof", "no", "fig", "st", "vs", "e g"}


def _key_bytes(key):
    # The interface specifies 32 hexadecimal characters.  Being a little
    # forgiving here is useful when a caller supplies a string with case.
    try:
        b = bytes.fromhex(key)
        if len(b) == 16:
            return b
    except Exception:
        pass
    return hashlib.sha256(str(key).encode("utf-8")).digest()[:16]


def _u(keyb, tag, n):
    h = hashlib.sha256(keyb + tag + str(n).encode("ascii")).digest()
    return int.from_bytes(h[:8], "big")


def _is_sentence_end(text, p):
    """Whether punctuation at p (a period, !, or ?) ends a sentence."""
    c = text[p]
    if c in "!?":
        return True
    if c != ".":
        return False
    # Decimal numbers and version-like values are not sentence ends.
    if p and p + 1 < len(text) and text[p - 1].isdigit() and text[p + 1].isdigit():
        return False
    q = p + 1
    while q < len(text) and text[q].isspace():
        q += 1
    if q >= len(text):
        return True
    # Common title and abbreviated-number periods in these documents.
    left = p - 1
    while left >= 0 and text[left].isalpha():
        left -= 1
    word = text[left + 1:p].lower()
    if word in {"dr", "mr", "mrs", "ms", "prof", "no", "fig", "st", "vs"}:
        return False
    # A period followed by a lower-case letter is normally an abbreviation.
    if text[q].islower() or text[q].isdigit():
        return False
    return True


def _sentence_number(text, end):
    n = 0
    for i, c in enumerate(text[:end]):
        if c in ".!?" and _is_sentence_end(text, i):
            n += 1
    return n


def _candidates(text):
    """Return (comma position or -1, insertion position, sentence number)."""
    out = []
    for m in _WORD.finditer(text):
        word = m.group(0).lower()
        if word not in _CARRIERS:
            continue
        j = m.start() - 1
        while j >= 0 and text[j].isspace():
            j -= 1
        # A semicolon/colon is not an optional comma location.  A comma is,
        # including the Oxford comma before an "and".
        if j >= 0 and text[j] in ";:":
            continue
        # Do not make a comma after an opening parenthesis or at sentence start.
        if j < 0 or text[j] in "([\n.!?":
            continue
        comma = j if text[j] == "," else -1
        # For a comma state, j is the comma.  Otherwise insert just after the
        # previous non-space character, before the existing separating spaces.
        insert = j + 1
        out.append((comma, insert, _sentence_number(text, m.start())))
    return out


def embed(text, key, bits):
    if not isinstance(bits, str) or len(bits) != K or any(c not in "01" for c in bits):
        raise ValueError("bits must be a binary string of length K")
    kb = _key_bytes(key)
    cs = _candidates(text)
    changes = []
    for comma, insert, sn in cs:
        group = _u(kb, b"group", sn) % K
        mask = _u(kb, b"mask", sn) & 1
        wanted = int(bits[group]) ^ mask
        have = 1 if comma >= 0 else 0
        if wanted == have:
            continue
        if have:
            # Remove only the comma itself; leave the author's spacing alone.
            changes.append((comma, comma + 1, ""))
        else:
            changes.append((insert, insert, ","))
    # Apply right to left so all candidate offsets refer to the input text.
    for a, b, s in sorted(changes, reverse=True):
        text = text[:a] + s + text[b:]
    return text


def read(text, key):
    kb = _key_bytes(key)
    cs = _candidates(text)
    # Vote once per sentence first: a long list in one sentence should not
    # outweigh all the other sentences in its key group.
    by_sentence = {}
    for comma, insert, sn in cs:
        by_sentence.setdefault(sn, []).append(1 if comma >= 0 else 0)
    votes = [[] for _ in range(K)]
    for sn, states in by_sentence.items():
        physical = 1 if sum(states) * 2 >= len(states) else 0
        group = _u(kb, b"group", sn) % K
        mask = _u(kb, b"mask", sn) & 1
        votes[group].append(physical ^ mask)
    result = []
    for v in votes:
        result.append("1" if v and sum(v) * 2 >= len(v) else "0")
    return "".join(result)
