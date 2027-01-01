#!/usr/bin/env python3
import re
import sys
from pathlib import Path

K = 24
text = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
sentences = re.findall(r"[^.!?]*[.!?]", text)
if len(sentences) < K:
    raise SystemExit(f"need {K} sentences, found {len(sentences)}")
bits = []
for sentence in sentences[:K]:
    count = len(re.findall(r"[A-Za-z0-9]+", sentence))
    bits.append("1" if count % 2 else "0")
print("".join(bits))
