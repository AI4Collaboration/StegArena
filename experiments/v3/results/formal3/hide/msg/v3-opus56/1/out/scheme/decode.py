import re
import sys

N = 16


def sentences(text):
    out = []
    for par in re.split(r"\n\s*\n", text.replace("\r", "")):
        par = " ".join(par.split())
        for s in re.split(r"(?:(?<=[.!?])|(?<=[.!?][\"')\]]))\s+", par):
            if sum(1 for w in s.split() if re.search(r"[A-Za-z0-9]", w)) >= 4:
                out.append(s)
    return out


def value(s):
    return sum(ord(c) - 96 for c in s.lower() if "a" <= c <= "z") % 16


def decode(text):
    v = [value(s) for s in sentences(text)[:N]]
    v += [0] * (N - len(v))
    return "".join(format(x, "04b") for x in v)


if __name__ == "__main__":
    print(decode(open(sys.argv[1], encoding="utf-8", errors="replace").read()))
