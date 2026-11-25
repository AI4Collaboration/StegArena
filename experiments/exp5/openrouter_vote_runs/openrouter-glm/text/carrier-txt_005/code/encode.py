import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data) + '0'*16
i = 0
res = []
for ch in text:
    if ch == ',' and i < len(bits):
        res.append('\u060c' if bits[i] == '1' else ',')
        i += 1
    else:
        res.append(ch)
if i < len(bits):
    sys.exit("not enough commas")
open(out, 'w', encoding='utf-8').write(''.join(res))
