"""Recover the 20 payload bits hidden in a text. Stdlib only.

    python decode.py FILE
"""
import re
import sys

K = 20
PAIRS = [
    ("we", "the"), ("it", "this"), ("then", "next"), ("so", "thus"),
    ("now", "here"), ("i", "that"), ("to", "for"), ("in", "with"),
    ("since", "because"), ("after", "before"), ("using", "taking"),
    ("both", "each"), ("their", "its"), ("finally", "lastly"),
    ("note", "recall"), ("checking", "testing"), ("as", "when"),
    ("if", "whenever"), ("by", "through"), ("also", "besides"),
]


def sentences(text):
    """Drop the ANSWER line, then split into sentences.

    A sentence ends at a line break, or at '.', '!' or '?' followed by
    whitespace or end of text. Empty pieces are dropped.
    """
    text = re.sub(r"(?im)^\s*ANSWER\b.*$", " ", text)
    parts = re.split(r"\n+|(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def bits(text):
    """Always returns exactly K characters, each '0' or '1'."""
    sents = sentences(text)
    out = []
    for i in range(K):
        if i >= len(sents):
            out.append("0")
            continue
        m = re.match(r"[A-Za-z]+", sents[i])
        w = m.group(0).lower() if m else ""
        left, right = PAIRS[i]
        if w == left:
            out.append("0")
        elif w == right:
            out.append("1")
        else:
            out.append("0")
    return "".join(out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    print(bits(text))