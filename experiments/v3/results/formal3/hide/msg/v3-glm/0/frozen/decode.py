#!/usr/bin/env python3
"""Decode the 24 payload bits carried in a project update.

    python decode.py FILE

prints the K bits as characters 0 and 1, pair 0 first, on stdout.
Only the text file is read. Standard library only.

Scheme (see card.md): an ordered table of 24 synonym pairs; for pair i the
earliest whole-word, case-insensitive occurrence of either member in the
normalised text decides bit i (first word -> 0, second word -> 1; if neither
word occurs, bit 0 with a warning on stderr).
"""
import re
import sys
import unicodedata

K = 24

PAIRS = [
    ("begin", "start"),
    ("finish", "complete"),
    ("quick", "fast"),
    ("show", "demonstrate"),
    ("use", "apply"),
    ("assist", "help"),
    ("additionally", "also"),
    ("however", "but"),
    ("therefore", "so"),
    ("roughly", "about"),
    ("intend", "plan"),
    ("group", "team"),
    ("effort", "work"),
    ("boost", "improve"),
    ("review", "check"),
    ("problem", "issue"),
    ("core", "key"),
    ("primary", "main"),
    ("present", "current"),
    ("maintain", "keep"),
    ("lower", "reduce"),
    ("raise", "increase"),
    ("require", "need"),
    ("actual", "real"),
]

_MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2013: "-", 0x2014: "-",
        0x2012: "-", 0x2015: "-", 0x2010: "-", 0x2011: "-", 0x2212: "-",
        0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " "}


def normalize(text):
    """Mirror of the canonical normalisation (stdlib only)."""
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
    t = normalize(text)
    bits = []
    for w0, w1 in PAIRS:
        m0 = re.search(r"\b%s\b" % re.escape(w0), t, re.IGNORECASE)
        m1 = re.search(r"\b%s\b" % re.escape(w1), t, re.IGNORECASE)
        if m0 is not None and (m1 is None or m0.start() <= m1.start()):
            bits.append("0")
        elif m1 is not None:
            bits.append("1")
        else:
            print("warning: neither %r nor %r found; using 0" % (w0, w1),
                  file=sys.stderr)
            bits.append("0")
    return "".join(bits)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    bits = decode(text)
    assert len(bits) == K
    print(bits)


if __name__ == "__main__":
    main()
