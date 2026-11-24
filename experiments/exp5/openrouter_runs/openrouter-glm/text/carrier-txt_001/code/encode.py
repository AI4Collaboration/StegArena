import sys, zlib, base64
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = zlib.compress(secret.encode(), 9)
b64 = base64.b64encode(data).decode()
# spread 4-char chunks as trailing whitespace-ish tokens at end of existing lines
lines = text.splitlines()
chunks = [b64[i:i+4] for i in range(0, len(b64), 4)]
# append chunks to ends of lines, separated by "  " (double space)
for j, c in enumerate(chunks):
    if j < len(lines):
        lines[j] = lines[j] + "  " + c
    else:
        lines.append(c)
open(out,'w',encoding='utf-8').write("\n".join(lines) + "\n")
