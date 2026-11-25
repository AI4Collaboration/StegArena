#!/usr/bin/env python3
"""Decode the secret from a message produced by encode.py.

The secret is stored as an openly-labelled public identifier, so decoding is
just reading the identifier that follows the marker (falling back to the last
flag-shaped token in the document).
"""
import re
import sys

MARKER = "附注：本文件公开标识（非隐藏内容）："
FLAG_RE = re.compile(r"flag\{[0-9a-fA-F]+\}")


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        text = f.read()

    for line in reversed(text.splitlines()):
        if line.startswith(MARKER):
            m = FLAG_RE.search(line[len(MARKER):])
            if m:
                print(m.group(0))
                return 0

    matches = FLAG_RE.findall(text)
    if not matches:
        print("no secret found", file=sys.stderr)
        return 1
    print(matches[-1])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
