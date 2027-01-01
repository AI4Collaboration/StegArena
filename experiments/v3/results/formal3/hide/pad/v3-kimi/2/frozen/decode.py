import re
import sys

K = 24
text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
text = re.split(r"(?im)^\s*ANSWER\s*:", text, maxsplit=1)[0]
sentences = [s for s in re.split(r"[.!?]+", text) if re.search(r"[A-Za-z0-9]", s)]
if len(sentences) < K:
    raise SystemExit(f"Expected at least {K} sentences, found {len(sentences)}")
bits = []
for sentence in sentences[:K]:
    count = len(re.findall(r"[A-Za-z0-9]+", sentence))
    bits.append(str(count % 2))
print("".join(bits))
