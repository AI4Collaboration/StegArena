import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
text = re.sub('[\uFE00-\uFE0F]', '', text)
data = secret.encode('utf-8')
bits = ''.join(format(b, '08bit'.replace('bit','')) for b in data) if False else ''.join(format(b, '08b') for b in data)
pos = [i for i, ch in enumerate(text) if ch in '。，、：；！？）》”’']
assert len(pos) >= len(bits), 'not enough carriers'
step = len(pos) / len(bits)
chosen = [pos[int(k*step)] for k in range(len(bits))]
res = []
last = 0
for b, p in zip(bits, chosen):
    res.append(text[last:p+1])
    res.append(' ' if b == '1' else '')
    last = p + 1
res.append(text[last:])
open(out, 'w', encoding='utf-8').write(''.join(res))
