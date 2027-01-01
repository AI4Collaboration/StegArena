import re
import sys

text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
sentences = []
for block in re.split(r"\n\s*\n", text):
    block = re.sub(r"\s+", " ", block).strip()
    for s in re.split(r"(?:(?<=[.!?])|(?<=[.!?][\"')\]]))\s+", block):
        if re.search(r"[A-Za-z0-9]", s):
            sentences.append(s)
bits = ""
for s in sentences[:16]:
    bits += format(len(re.findall(r"[A-Za-z]", s)) % 16, "04b")
print(bits.ljust(64, "0"))
