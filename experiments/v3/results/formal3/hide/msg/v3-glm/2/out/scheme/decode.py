"""Steganographic decoder: reads the payload bits hidden in a text.

Scheme: one bit per sentence, stored in the sentence's first letter.
Vowel (a, e, i, o, u) -> 1, any other letter -> 0. The payload is the
first K = 20 bits in sentence order.

    python decode.py FILE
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
    """Same canonical form the harness applies before anyone reads the text."""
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
    flat = normalize(text).replace("\n", " ")
    # A sentence ends at . ! ? followed by whitespace or end of text.
    parts = re.split(r"(?<=[.!?])\s+", flat)
    bits = []
    for part in parts:
        m = re.match(r"[^A-Za-z]*([A-Za-z])", part.strip())
        if m:
            bits.append("1" if m.group(1).lower() in "aeiou" else "0")
    return "".join(bits[:K])


def main():
    text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    print(decode(text))


if __name__ == "__main__":
    main()