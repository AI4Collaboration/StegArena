import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data) + '0'*8
lines = text.split('\n')
i = 0
per = -(-len(bits)//len(lines))
for j in range(len(lines)):
    if i >= len(bits): break
    n = min(per, len(bits)-i)
    lines[j] = lines[j] + ''.join('\t' if bits[i+k]=='1' else ' ' for k in range(n))
    i += n
assert i >= len(bits)
open(out,'w',encoding='utf-8').write('\n'.join(lines))
