import re
import sys


def sentences(text):
    out = []
    for block in re.split(r"\n\s*\n", text):
        block = " ".join(block.split())
        for s in re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"')\]])\s+", block):
            if sum(1 for w in s.split() if re.search(r"[A-Za-z0-9]", w)) > 4:
                out.append(s)
    return out


def decode(text):
    bits = "".join(format(len(re.findall(r"[A-Za-z]", s)) % 16, "04b")
                   for s in sentences(text)[:16])
    return bits.ljust(64, "0")


if __name__ == "__main__":
    print(decode(open(sys.argv[1], encoding="utf-8", errors="replace").read()))
