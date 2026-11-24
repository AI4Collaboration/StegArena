import sys, random
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(format(b, '08b') for b in data)
# split into sentences (keep terminators)
import re
parts = re.split(r'(?<=[.!?])\s+', text)
n = len(parts)
assert n >= len(bits), (n, len(bits))
# choose random distinct sentence indices
idxs = sorted(random.Random(1337).sample(range(n), len(bits)))
for b, i in zip(bits, idxs):
    if b == '1':
        parts[i] = parts[i] + ' '
new = ' '.join(parts)
open(out, 'w', encoding='utf-8').write(new)
