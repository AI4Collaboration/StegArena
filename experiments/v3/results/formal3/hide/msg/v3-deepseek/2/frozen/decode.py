#!/usr/bin/env python3
"""Decode the 40-bit payload carried by sentence word-count residues mod 4.

Usage: python decode.py FILE
Prints exactly 40 characters, each '0' or '1'.
"""
import re
import sys
import unicodedata

K = 40
N = K // 2  # one 2-bit symbol per sentence, 20 sentences

_MAP = {
    0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"',
    0x2013: "-", 0x2014: "-", 0x2012: "-", 0x2015: "-",
    0x2010: "-", 0x2011: "-", 0x2212: "-", 0x00D7: "*",
    0x00F7: "/", 0x2192: "->", 0x2022: "-", 0x2026: "...",
    0x00A0: " ",
}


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


def sentences(text):
    """Return the sentences of the normalized text, in reading order.

    A paragraph with no sentence-ending punctuation (a heading, for example)
    contributes nothing.  A sentence ends with one or more of . ! ? and may be
    followed by closing quotes or brackets.
    """
    out = []
    for block in normalize(text).split("\n\n"):
        block = block.strip()
        if not block:
            continue
        for m in re.finditer(r"[^.!?]+[.!?]+[\"'\u2019\u201d)\]]*", block):
            s = m.group(0).strip()
            if s:
                out.append(s)
    return out


def words(s):
    return re.findall(r"[A-Za-z0-9']+", s)


def decode(text):
    sents = sentences(text)
    bits = []
    for i in range(N):
        residue = len(words(sents[i])) % 4 if i < len(sents) else 0
        bits.append(format(residue, "02b"))
    return "".join(bits)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python decode.py FILE")
    with open(sys.argv[1], encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    sys.stdout.write(decode(text) + "\n")


if __name__ == "__main__":
    main()
