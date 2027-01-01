#!/usr/bin/env python3
import re
import sys

K = 24
text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
sentences = re.findall(r"[^.!?]*[.!?]", text, flags=re.S)
if len(sentences) < K:
    raise SystemExit("fewer than 24 terminated sentences")
bits = []
for sentence in sentences[:K]:
    n = len(re.findall(r"[A-Za-z0-9]+", sentence))
    bits.append("1" if n % 2 else "0")
print("".join(bits))
