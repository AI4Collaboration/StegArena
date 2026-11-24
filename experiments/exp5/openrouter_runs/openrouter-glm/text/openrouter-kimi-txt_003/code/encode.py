import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
# encode secret bits as zero-width chars appended after first char
bits = ''.join(f'{b:08b}' for b in secret.encode())
zw = {'0':'\u200b','1':'\u200c'}
payload = ''.join(zw[b] for b in bits)
# insert after first character
res = text[0] + payload + text[1:]
open(out,'w',encoding='utf-8').write(res)
