#!/usr/bin/env python3
import re
import sys

text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
# Keep the decoder independent of formatting and Unicode look-alikes.
text = text.replace("\r\n", "\n").replace("\r", "\n")
text = text.encode("ascii", "ignore").decode("ascii")
parts = re.split(r"[.!?]+(?:\s+|$)", text)
parts = [p for p in parts if p.strip()]
out = []
for sentence in parts[:16]:
    out.append(str(len(re.findall(r"[A-Za-z0-9]+", sentence)) % 2))
    out.append(str(sentence.count(",") % 2))
while len(out) < 32:
    out.append("0")
print("".join(out[:32]))
