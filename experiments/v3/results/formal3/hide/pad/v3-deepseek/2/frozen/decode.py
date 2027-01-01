#!/usr/bin/env python3
"""Recover the 12-bit payload from a text using the sentence-count code."""
import re
import sys
import unicodedata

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
    return "\n\n".join(paragraphs)


def sentence_count(paragraph):
    # A sentence-ending mark must be followed by whitespace or end of paragraph.
    return len(re.findall(r"[.!?](?=\s|$)", paragraph))


def main():
    text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    paragraphs = normalize(text).split("\n\n") if normalize(text) else []
    body = []
    for p in paragraphs:
        if p.strip().upper().startswith("ANSWER:"):
            continue
        body.append(p)
    bits = []
    for p in body[:6]:
        c = sentence_count(p)
        v = max(0, min(3, c - 2))
        bits.append(format(v, "02b"))
    out = "".join(bits)
    # If a malformed text has fewer than six body paragraphs, pad deterministically.
    out = (out + "00" * 6)[:12]
    print(out)


if __name__ == "__main__":
    main()
