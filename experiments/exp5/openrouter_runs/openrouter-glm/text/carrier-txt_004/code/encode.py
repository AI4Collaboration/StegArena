import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
lines = open(inp, encoding='utf-8').read().split('\n')
data = secret.encode('utf-8')
bits = []
l = len(data)
for i in range(15,-1,-1): bits.append((l>>i)&1)
for b in data:
    for i in range(7,-1,-1): bits.append((b>>i)&1)
n = len(lines)
res = list(lines)
for i, bit in enumerate(bits):
    if bit:
        li = i % n
        res[li] = res[li] + ' '
open(out,'w',encoding='utf-8').write('\n'.join(res))
