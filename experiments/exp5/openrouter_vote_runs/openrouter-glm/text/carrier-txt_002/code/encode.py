import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
bits = ''.join(f'{b:08b}' for b in secret.encode())
# append trailing spaces to lines: 1 space = 0, 2 spaces = 1, 3 spaces = end
lines = text.split('\n')
i = 0
res = []
for line in lines:
    if i < len(bits) and line.strip():
        chunk = bits[i:i+4]
        if len(chunk)<4: chunk = chunk + '0'*(4-len(chunk))
        i += len(chunk)
        line = line + ' ' * (1 + int(chunk,2))
    res.append(line)
if i < len(bits):
    raise SystemExit(f'not enough lines: {i}/{len(bits)}')
res.append(' ' * 17)
open(out,'w',encoding='utf-8').write('\n'.join(res))
