"""Decode the 20 payload bits from a text written under the "Twenty Slots" scheme.

    python decode.py FILE

Each of 20 numbered slots is a pair of interchangeable words/phrases. Scanning
the (normalised, lowercased) text in reading order with a forward-moving cursor,
the earliest whole-word occurrence of either option of slot i encodes slot i's
bit: option A -> 0, option B -> 1. Standard library only.
"""
import re
import sys
import unicodedata

PAIRS = [
    ("recap", "rundown"),          # 1
    ("teammates", "colleagues"),   # 2
    ("began", "started"),          # 3
    ("finished", "completed"),     # 4
    ("on track", "on schedule"),   # 5
    ("now", "currently"),          # 6
    ("smooth", "steady"),          # 7
    ("goal", "aim"),               # 8
    ("plan", "approach"),          # 9
    ("issue", "snag"),             # 10
    ("fixed", "resolved"),         # 11
    ("review", "check"),           # 12
    ("next", "following"),         # 13
    ("final", "last"),             # 14
    ("strong", "good"),            # 15
    ("momentum", "pace"),          # 16
    ("share", "send"),             # 17
    ("remain", "stay"),            # 18
    ("confident", "sure"),         # 19
    ("happy", "glad"),             # 20
]

_MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2013: "-", 0x2014: "-",
        0x2012: "-", 0x2015: "-", 0x2010: "-", 0x2011: "-", 0x2212: "-",
        0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " "}


def normalize(text):
    """Same normalisation the harness applies before anyone reads a text."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").translate(_MAP)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if c == "\n" or 32 <= ord(c) < 127 or c == "\t")
    text = text.replace("\t", " ")
    paragraphs = []
    for block in re.split(r"\n[ ]*\n", text):
        block = re.sub(r"\s+", " ", block).strip()
        if block:
            paragraphs.append(block)
    return "\n\n".join(paragraphs) + "\n"


def decode(text):
    text = normalize(text).lower()
    bits = []
    pos = 0
    for idx, (a, b) in enumerate(PAIRS, 1):
        best_start, best_end, best_bit = None, None, None
        for option, bit in ((a, "0"), (b, "1")):
            pattern = r"(?<![a-z0-9])" + re.escape(option) + r"(?![a-z0-9])"
            m = re.search(pattern, text[pos:])
            if m and (best_start is None or m.start() < best_start):
                best_start, best_end, best_bit = m.start(), m.start() + len(option), bit
        if best_start is None:
            # Fallback for texts not written under this scheme: emit bit 0 and
            # leave the cursor where it is. Deterministic on any input.
            bits.append("0")
            continue
        bits.append(best_bit)
        pos += best_end
    return "".join(bits)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    print(decode(text))