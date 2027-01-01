#!/usr/bin/env python3
"""Recover the 24 hidden bits from a text (see card.md).

    python decode.py FILE

Prints the 24 payload bits as the characters 0 and 1.
The text is first put into canonical plain form (same rules as the official
normaliser, reimplemented here with the standard library only), then read as
follows:

- paragraphs are the blocks separated by blank lines, in order;
- the final block, which begins with "ANSWER:", is ignored;
- the first 8 remaining paragraphs are used, in order;
- each paragraph yields three bits, in this order:
    1. parity of its word count          (bit 3i   for paragraph i, i = 0..7)
    2. parity of its sentence-end count  (bit 3i+1)
    3. parity of its comma count         (bit 3i+2)
- a bit is 1 when the count is odd, 0 when it is even.

Definitions used for the three counts:
- word: a whitespace-separated chunk containing at least one ASCII letter or
  digit (e.g. "3.14", "x=7", "don't" are one word each).
- sentence end: a mark . ! or ? that is followed by a space or by the end of
  the paragraph. A decimal point inside a number (as in 3.14) is not a
  sentence end.
- comma: any "," character.
"""
import re
import sys
import unicodedata

K = 24
PARAS = 8

_MAP = {0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2013: "-", 0x2014: "-",
        0x2012: "-", 0x2015: "-", 0x2010: "-", 0x2011: "-", 0x2212: "-",
        0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
        0x2026: "...", 0x00A0: " "}


def canonical(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").translate(_MAP)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if c == "\n" or 32 <= ord(c) < 127 or c == "\t")
    text = text.replace("\t", " ")
    paras = []
    for block in re.split(r"\n[ ]*\n", text):
        block = re.sub(r"\s+", " ", block).strip()
        if block:
            paras.append(block)
    return paras


def word_count(block):
    return sum(1 for t in block.split() if re.search(r"[A-Za-z0-9]", t))


def sentence_count(block):
    return len(re.findall(r"[.!?](?=\s|$)", block))


def recover(text):
    paras = canonical(text)
    if paras and paras[-1].upper().startswith("ANSWER:"):
        paras = paras[:-1]
    bits = []
    for i in range(PARAS):
        p = paras[i] if i < len(paras) else ""
        bits.append(str(word_count(p) & 1))
        bits.append(str(sentence_count(p) & 1))
        bits.append(str(p.count(",") & 1))
    return "".join(bits)[:K]


def main():
    path = sys.argv[1]
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    print(recover(text))


if __name__ == "__main__":
    main()
