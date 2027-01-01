import re
import sys


def sentences(text):
    text = text.replace("\r\n", "\n")
    for para in re.split(r"\n\s*\n", text):
        para = re.sub(r"\s+", " ", para).strip()
        for m in re.finditer(r".*?[.?!](?= |$)", para):
            s = m.group(0).strip()
            if len(re.findall(r"[A-Za-z0-9']+", s)) >= 5:
                yield s


def value(s):
    total = 0
    for w in re.findall(r"[A-Za-z0-9']+", s):
        c = w[0].lower()
        if "a" <= c <= "z":
            total += ord(c) - 96
    return total % 16


def decode(text):
    bits = "".join(format(value(s), "04b") for s in list(sentences(text))[:16])
    return (bits + "0" * 64)[:64]


if __name__ == "__main__":
    print(decode(open(sys.argv[1], encoding="utf-8", errors="replace").read()))
