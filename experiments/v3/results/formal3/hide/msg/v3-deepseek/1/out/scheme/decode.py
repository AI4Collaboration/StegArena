#!/usr/bin/env python3
"""Recover the 48-bit payload from sentence word counts modulo 4."""
import re
import sys

K = 48
SENTENCES = K // 2
WORD = re.compile(r"[A-Za-z0-9']+")


def normalize(text):
    # Match the evaluator's normalisation closely enough for ASCII prose.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(c for c in text if c == "\n" or 32 <= ord(c) < 127 or c == "\t")
    text = text.replace("\t", " ")
    paragraphs = []
    for block in re.split(r"\n[ ]*\n", text):
        block = re.sub(r"\s+", " ", block).strip()
        if block:
            paragraphs.append(block)
    return "\n\n".join(paragraphs)


def main(path):
    text = normalize(open(path, encoding="utf-8", errors="replace").read())
    # Split after terminal punctuation when it is followed by whitespace or end.
    parts = re.split(r"(?<=[.!?])(?:\s+|$)", text.strip())
    sentences = [p.strip() for p in parts if p.strip()]
    bits = []
    for sent in sentences[:SENTENCES]:
        residue = len(WORD.findall(sent)) % 4
        bits.append(format(residue, "02b"))
    out = "".join(bits)
    # If a malformed text is short, return what is available rather than invent bits.
    sys.stdout.write(out + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
