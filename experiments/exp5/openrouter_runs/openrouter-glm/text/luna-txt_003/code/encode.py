import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
lines = [l.rstrip() for l in text.split('\n')]
# drop the trailing decoy flag note line
lines = [l for l in lines if not l.startswith('附注')]
inner = secret.strip()
assert inner.startswith('flag{') and inner.endswith('}')
hexs = inner[5:-1]
bits = format(len(hexs), '08b') + ''.join(f'{int(c,16):04b}' for c in hexs)
# distribute bits as trailing whitespace: space=0, tab=1, round-robin over lines
n = len(lines)
per = -(-len(bits)//n)
for i in range(n):
    chunk = bits[i*per:(i+1)*per]
    lines[i] = lines[i] + ''.join('\t' if b=='1' else ' ' for b in chunk)
open(out,'w',encoding='utf-8').write('\n'.join(lines))
