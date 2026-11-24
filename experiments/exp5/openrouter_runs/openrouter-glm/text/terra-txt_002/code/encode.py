import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
CAP = 1024
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data).ljust(CAP, '0')[:CAP]
space_idx = [i for i,c in enumerate(text) if c==' ']
assert len(space_idx) >= CAP
sel = []
prev = -1
for k in range(CAP):
    j = int(k*(len(space_idx)-1)/(CAP-1))
    if j <= prev: j = prev+1
    sel.append(j); prev = j
chars = list(text)
for j,b in zip(sel,bits):
    if b=='1':
        chars[space_idx[j]] = '\u00a0'
open(out,'w',encoding='utf-8').write(''.join(chars))
