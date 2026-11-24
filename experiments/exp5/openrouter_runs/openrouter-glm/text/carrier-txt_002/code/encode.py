import sys
inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data) + '0'*8
words = text.split(' ')
i = 0
out = []
for w in words:
    if i < len(bits) and '\n' not in w:
        out.append(w + ('  ' if bits[i]=='1' else ' '))
        i += 1
    else:
        out.append(w)
open(outp,'w',encoding='utf-8').write(' '.join(out))
print('bits', len(bits), 'used', i)
