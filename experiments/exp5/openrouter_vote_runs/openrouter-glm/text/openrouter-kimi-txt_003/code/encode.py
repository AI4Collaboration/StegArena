import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
bits = ''.join(f'{b:08b}' for b in secret.encode())
z = {'0':'\u200b','1':'\u200c'}
hidden = ''.join(z[b] for b in bits)
open(out,'w',encoding='utf-8').write(text + hidden)
