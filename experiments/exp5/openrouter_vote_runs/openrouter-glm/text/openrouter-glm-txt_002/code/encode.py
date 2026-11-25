import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data)
PUNCT = ',.;:'
marks = [i for i,c in enumerate(text) if c in PUNCT]
need = (len(bits)+1)//2
assert len(marks) >= need, (len(marks), need)
bits += '0' * (need*2 - len(bits))
res = list(text)
for k in range(need):
    m = marks[k]
    two = bits[2*k:2*k+2]
    res[m] = text[m] + (' ' * int(two, 2))
open(out,'w',encoding='utf-8').write(''.join(res))
