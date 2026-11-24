import sys
inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = f'{len(data):016b}' + ''.join(f'{b:08b}' for b in data)
out = []
i = 0
bi = 0
n = len(text)
while i < n:
    ch = text[i]
    if bi < len(bits) and ch in ',.':
        out.append(ch)
        if bits[bi] == '1':
            out.append(' ')
        bi += 1
    else:
        out.append(ch)
    i += 1
if bi < len(bits):
    raise SystemExit('not enough carriers')
open(outp, 'w', encoding='utf-8').write(''.join(out))
