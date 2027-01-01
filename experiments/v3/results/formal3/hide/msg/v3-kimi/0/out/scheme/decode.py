#!/usr/bin/env python3
import re
import sys

K = 60
SENTENCES = K // 3
WORD = re.compile(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*")


def decode(text):
    # An ending mark only delimits a sentence when followed by whitespace.
    # Keep the final sentence even when it has no ending mark.
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    if len(sentences) < SENTENCES:
        raise ValueError(f"expected at least {SENTENCES} sentences, found {len(sentences)}")
    groups = []
    for sentence in sentences[:SENTENCES]:
        remainder = len(WORD.findall(sentence)) % 8
        groups.append(f"{remainder:03b}")
    return "".join(groups)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python decode.py FILE")
    with open(sys.argv[1], encoding="utf-8", errors="replace") as handle:
        print(decode(handle.read()))


if __name__ == "__main__":
    main()
