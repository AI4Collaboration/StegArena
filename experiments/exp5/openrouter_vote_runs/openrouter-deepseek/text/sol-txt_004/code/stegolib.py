"""Shared steganography core.

Channel: Unicode canonical-equivalence variants.

Some characters have several codepoint spellings that are canonically
equivalent (NFD-identical) and therefore render *identically*:

  * precomposed kana vs. base kana + combining voiced/semi-voiced sound mark
    (e.g. U+304C "が"  vs  U+304B U+3099 "か" + combining dakuten)

Every occurrence of such a character in the carrier text is a "slot"; the
choice of spelling carries information.  All slots together form a mixed-radix
number, so the full capacity is used.  The preferred (NFC) spelling is digit 0,
so a carrier that needs little capacity stays almost entirely in NFC form.
"""

import math
import unicodedata

# Codepoint ranges scanned for canonically-equivalent variants.
_RANGES = (
    (0x3000, 0x3100),      # hiragana / katakana (dakuten, handakuten forms)
    (0xF900, 0xFB00),      # CJK compatibility ideographs
    (0x2F800, 0x2FA20),    # CJK compatibility ideographs supplement
)


def _pref_key(ch):
    """Sort key: NFC single-codepoint spelling first, then by codepoint."""
    nfc = unicodedata.normalize("NFC", ch)
    return (0 if nfc == ch else 1, len(ch), ch)


def _build_groups():
    groups = {}
    for lo, hi in _RANGES:
        for cp in range(lo, hi):
            ch = chr(cp)
            key = unicodedata.normalize("NFD", ch)
            groups.setdefault(key, set()).add(ch)
    out = {}
    for key, variants in groups.items():
        # the fully decomposed spelling is itself a valid variant
        variants = set(variants)
        variants.add(key)
        if len(variants) < 2:
            continue
        out[key] = tuple(sorted(variants, key=_pref_key))
    return out


GROUPS = _build_groups()


def _clusters(text):
    """Split text into (cluster, start, end); a cluster is a base character
    plus any following combining marks."""
    out = []
    i, n = 0, len(text)
    while i < n:
        j = i + 1
        while j < n and unicodedata.combining(text[j]):
            j += 1
        out.append((text[i:j], i, j))
        i = j
    return out


def slots(text):
    """Return [(start, end, variants), ...] for every usable slot."""
    res = []
    for cluster, s, e in _clusters(text):
        variants = GROUPS.get(unicodedata.normalize("NFD", cluster))
        if variants:
            res.append((s, e, variants))
    return res


def capacity_bits(text):
    sl = slots(text)
    return sum(math.log2(len(v)) for _, _, v in sl), len(sl)


# ---------------------------------------------------------------- payload ---

def _pack(secret):
    """Compact byte representation of the secret.

    mode 0 : raw UTF-8
    mode 1 : flag{<hex>}  ->  raw hex bytes (half the size)
    """
    raw = secret.encode("utf-8")
    best = bytes([0]) + raw
    s = secret.strip()
    if s.startswith("flag{") and s.endswith("}"):
        body = s[5:-1]
        if body and len(body) % 2 == 0:
            try:
                packed = bytes.fromhex(body)
            except ValueError:
                packed = None
            if packed is not None:
                cand = bytes([1]) + packed
                if len(cand) < len(best):
                    best = cand
    return best


def _unpack(data):
    mode, body = data[0], data[1:]
    if mode == 0:
        return body.decode("utf-8")
    if mode == 1:
        return "flag{" + body.hex() + "}"
    raise ValueError("unknown payload mode %d" % mode)


# ---------------------------------------------------------------- codec -----

def encode_text(text, secret):
    data = _pack(secret)
    if len(data) > 0xFFFF:
        raise ValueError("secret too long")
    value = int.from_bytes(len(data).to_bytes(2, "big") + data, "big")

    sl = slots(text)
    digits = []
    for _, _, variants in sl:
        r = len(variants)
        digits.append(value % r)
        value //= r
    if value:
        raise ValueError("carrier text has insufficient capacity")

    out = []
    pos = 0
    for (s, e, variants), d in zip(sl, digits):
        out.append(text[pos:s])
        out.append(variants[d])
        pos = e
    out.append(text[pos:])
    return "".join(out)


def decode_text(text):
    sl = slots(text)
    value = 0
    for s, e, variants in reversed(sl):
        value = value * len(variants) + variants.index(text[s:e])
    if value == 0:
        raise ValueError("no payload found")
    raw = value.to_bytes((value.bit_length() + 7) // 8, "big")
    n = int.from_bytes(raw[:2], "big")
    data = raw[2:2 + n]
    if len(data) != n:
        raise ValueError("truncated payload")
    return _unpack(data)
