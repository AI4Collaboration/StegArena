#!/usr/bin/env python3
"""decode.py FILE -- print the K payload bits of a text as characters 0 and 1.

Scheme: 20 synonym pairs (see card.md). After canonical normalisation, the
text is split into lowercase word tokens; for pair i the bit is 0 or 1
according to which of the pair's two words occurs last in the text.
Standard library only.
"""
import re
import sys
import unicodedata

K = 20

PAIRS = [
    ("also", "additionally"),      # 0
    ("then", "next"),              # 1
    ("so", "therefore"),           # 2
    ("since", "because"),          # 3
    ("about", "around"),           # 4
    ("roughly", "approximately"),  # 5
    ("compute", "calculate"),      # 6
    ("check", "verify"),           # 7
    ("get", "obtain"),             # 8
    ("use", "apply"),              # 9
    ("find", "determine"),         # 10
    ("show", "demonstrate"),       # 11
    ("but", "however"),            # 12
    ("begin", "start"),            # 13
    ("end", "finish"),             # 14
    ("hence", "thus"),             # 15
    ("exactly", "precisely"),      # 16
    ("note", "observe"),           # 17
    ("quick", "fast"),             # 18
    ("finally", "lastly"),         # 19
]

_MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2013: "-", 0x2014: "-",
        0x2012: "-", 0x2015: "-", 0x2010: "-", 0x2011: "-", 0x2212: "-",
        0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " "}


def normalize(text):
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
    toks = re.findall(r"[a-z]+", normalize(text).lower())
    last = {}
    for i, w in enumerate(toks):
        last[w] = i
    bits = []
    for a, b in PAIRS[:K]:
        ia, ib = last.get(a), last.get(b)
        if ia is None and ib is None:
            bits.append("0")  # pair absent: default bit
            continue
        if ib is None:
            bits.append("0")
        elif ia is None:
            bits.append("1")
        else:
            bits.append("0" if ia > ib else "1")
    return "".join(bits)


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    print(decode(text))


if __name__ == "__main__":
    main()
