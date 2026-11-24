import sys, zlib, base64
text = open(sys.argv[1], encoding='utf-8').read()
chunks = []
for line in text.splitlines():
    if line.endswith("  " + line.split("  ")[-1]) and "  " in line:
        pass
# simpler: collect tokens after double-space at line ends
for line in text.splitlines():
    idx = line.rfind("  ")
    if idx >= 0 and len(line) - idx - 2 == 4:
        chunks.append(line[idx+2:])
b64 = "".join(chunks)
print(zlib.decompress(base64.b64decode(b64)).decode())
