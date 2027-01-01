import re
import sys

K = 32
SENTENCES = K // 2


def decode(text):
    body = re.split(r"(?m)^ANSWER:", text, maxsplit=1)[0]
    sentences = re.findall(r"[^.!?]+[.!?]", body, flags=re.S)
    if len(sentences) < SENTENCES:
        raise ValueError("expected at least 16 sentences")
    bits = []
    for sentence in sentences[:SENTENCES]:
        words = re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?", sentence)
        bits.append(format(len(words) % 4, "02b"))
    return "".join(bits)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8", errors="replace") as handle:
        print(decode(handle.read()))
