import re
import sys


def sentences(text):
    text = text.replace("\r\n", "\n")
    out = []
    for block in re.split(r"\n\s*\n", text):
        block = re.sub(r"\s+", " ", block).strip()
        start = 0
        for m in re.finditer(r"[.!?]+[\"')\]]*(?= |$)", block):
            out.append(block[start:m.end()].strip())
            start = m.end()
    return out


def value(sentence):
    return sum(ord(c) - 96 for c in sentence.lower() if "a" <= c <= "z") % 16


def decode(text):
    bits = "".join(format(value(s), "04b") for s in sentences(text)[:16])
    return (bits + "0" * 64)[:64]


if __name__ == "__main__":
    print(decode(open(sys.argv[1], encoding="utf-8", errors="replace").read()))
