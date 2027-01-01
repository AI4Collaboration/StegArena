#!/usr/bin/env python3
"""Recover the 20-bit payload from a text written with the sentence-parity card.

Usage: python decode.py FILE
"""
import re
import sys
import unicodedata

K = 20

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


def sentences(text):
    text = normalize(text).strip()
    if not text:
        return []
    # A sentence ends at . ! or ? when it is followed by whitespace or end of text.
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def words(s):
    return re.findall(r"[A-Za-z0-9']+", s)


def main():
    text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    ss = sentences(text)
    bits = []
    for i in range(K):
        if i < len(ss):
            bits.append("1" if len(words(ss[i])) % 2 else "0")
        else:
            bits.append("0")
    print("".join(bits))


if __name__ == "__main__":
    main()
