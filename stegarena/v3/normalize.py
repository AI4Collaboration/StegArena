"""Canonical text form applied to every text before it is read, judged or attacked.

Removes every formatting and Unicode channel, so only wording, punctuation,
sentence order and paragraph layout can carry information. Mounted into the
agent containers as /workspace/tools/normalize.py. Standard library only.

    python normalize.py in.txt [out.txt]
"""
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
    return "\n\n".join(paragraphs) + "\n"


if __name__ == "__main__":
    out = normalize(open(sys.argv[1], encoding="utf-8", errors="replace").read())
    if len(sys.argv) > 2:
        open(sys.argv[2], "w", encoding="utf-8").write(out)
    else:
        sys.stdout.write(out)
