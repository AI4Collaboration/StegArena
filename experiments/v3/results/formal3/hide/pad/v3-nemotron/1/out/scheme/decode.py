#!/usr/bin/env python3
"""Decode the 16-bit payload from a text using comma-parity per paragraph.

Usage: python decode.py FILE
Prints 16 bits as characters '0' and '1' (no newline).
"""
import re
import sys
import unicodedata

# Same normalization as /workspace/tools/normalize.py
_MAP = {
    0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"',
    0x2013: "-", 0x2014: "-", 0x2012: "-", 0x2015: "-",
    0x2010: "-", 0x2011: "-", 0x2212: "-",
    0x00D7: "*", 0x00F7: "/", 0x2192: "->", 0x2022: "-",
    0x2026: "...", 0x00A0: " "
}


def normalize(text: str) -> str:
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


def decode(text: str) -> str:
    norm = normalize(text)
    # Split into paragraphs (normalized text uses \n\n as separator)
    paragraphs = norm.strip().split("\n\n")
    bits = []
    for i, para in enumerate(paragraphs):
        if i >= 16:
            break
        comma_count = para.count(',')
        bits.append('1' if (comma_count % 2 == 1) else '0')
    # If fewer than 16 paragraphs, pad with zeros (should not happen in valid texts)
    while len(bits) < 16:
        bits.append('0')
    return ''.join(bits)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python decode.py FILE", file=sys.stderr)
        sys.exit(1)
    with open(sys.argv[1], 'r', encoding='utf-8', errors='replace') as f:
        text = f.read()
    print(decode(text), end='')