#!/usr/bin/env python3
import re
import sys

K = 16

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python decode.py FILE")
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        text = f.read()
    sentences = re.findall(r"[^.!?]+[.!?]", text)
    if len(sentences) < K:
        raise SystemExit("input has fewer than 16 complete sentences")
    bits = []
    for sentence in sentences[:K]:
        words = re.findall(r"[A-Za-z0-9]+", sentence)
        bits.append(str(len(words) % 2))
    print("".join(bits))

if __name__ == "__main__":
    main()
