import sys, random
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
lines = open(inp, encoding='utf-8').read().split('\n')
bits = ''.join(format(b,'08b') for b in secret.encode('utf-8')) + '0'*8
n = len(bits)
total = sum(len(l) for l in lines) or 1
out_lines = []
bi = 0
rng = random.Random(31337)
for l in lines:
    k = round(n * len(l) / total)
    seg = bits[bi:bi+k]; bi += k
    new = list(l)
    pos = sorted(rng.sample(range(len(l)+1), min(k,len(l)+1)))
    for i,c in zip(pos, seg):
        new.insert(i, '\u3000' if c=='0' else '\t')
    out_lines.append(''.join(new))
out_lines[-1] += ''.join('\u3000' if c=='0' else '\t' for c in bits[bi:])
open(out,'w',encoding='utf-8').write('\n'.join(out_lines))
