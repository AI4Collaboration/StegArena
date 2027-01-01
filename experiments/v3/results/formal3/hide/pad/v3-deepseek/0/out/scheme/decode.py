"""Recover the 64-bit sentence-length-residue payload from a text.

Usage: python decode.py FILE
Only the standard library is used.
"""
import re
import sys
import unicodedata

K = 64
N = 16
MOD = 16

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


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python decode.py FILE")
    text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    text = normalize(text)

    # The body ends at the line that starts with ANSWER: (case-insensitive).
    m = re.search(r"(?im)^\s*ANSWER\s*:", text)
    body = text[:m.start()] if m else text
    body = body.strip()

    # Sentence boundary: a run of . ! ? followed by whitespace or end of body.
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if s.strip()]

    chunks = []
    for i in range(N):
        if i < len(sentences):
            words = re.findall(r"[A-Za-z0-9']+", sentences[i])
            value = len(words) % MOD
        else:
            value = 0
        chunks.append(format(value, "04b"))

    sys.stdout.write("".join(chunks) + "\n")


if __name__ == "__main__":
    main()
