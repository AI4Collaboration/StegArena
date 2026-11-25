import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data)
pat = re.compile(r'(?<=[.!?;:,])(\s+)')
res = []
pos = 0
i = 0
for m in pat.finditer(text):
    res.append(text[pos:m.start()])
    orig = m.group(1)
    if i < len(bits) and '\n' not in orig:
        res.append('  ' if bits[i]=='1' else ' ')
        i += 1
    else:
        res.append(orig)
    pos = m.end()
res.append(text[pos:])
open(out,'w',encoding='utf-8').write(''.join(res))
