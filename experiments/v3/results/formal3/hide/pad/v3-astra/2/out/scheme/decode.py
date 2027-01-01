#!/usr/bin/env python3
import re
import sys

text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
parts = [p for p in re.split(r"[.!?]+", text) if p.strip()]
if len(parts) < 32:
    raise SystemExit("fewer than 32 sentences")
bits = []
for part in parts[:32]:
    m = re.search(r"[A-Za-z]", part)
    if m is None:
        raise SystemExit("carrier sentence has no ASCII letter")
    bits.append("0" if m.group(0).lower() <= "m" else "1")
print("".join(bits))
