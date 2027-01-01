import re
import sys

K = 64


def sentences(text):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        for piece in re.split(r"(?<=[.!?])\s+", block.strip()):
            if sum(1 for w in piece.split() if re.search(r"[A-Za-z0-9]", w)) >= 5:
                out.append(piece)
    return out


def checksum(s):
    total = 0
    for c in s.lower():
        if "a" <= c <= "z":
            total += ord(c) - 96
        elif "0" <= c <= "9":
            total += int(c)
    return total


def decode(text):
    ss = sentences(text)
    bits = ""
    if ss:
        q, r = divmod(K, len(ss))
        for i, s in enumerate(ss):
            b = q + (1 if i < r else 0)
            if b:
                bits += format(checksum(s) % (1 << b), "0%db" % b)
    return (bits + "0" * K)[:K]


if __name__ == "__main__":
    print(decode(open(sys.argv[1], encoding="utf-8", errors="replace").read()))
