import sys
src, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(src, encoding='utf-8').read()
bits = ''.join(f'{ord(c):08b}' for c in secret) + '0'*8
res = []
i = 0
for ch in text:
    res.append(ch)
    if i < len(bits) and ch not in '\n':
        res.append('\u200b' if bits[i]=='0' else '\u200c')
        i += 1
open(out, 'w', encoding='utf-8').write(''.join(res))
