import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
bits = ''.join(f'{ord(c):08b}' for c in secret) + '00000000'
out_chars = []
i = 0
bi = 0
n = len(text)
while i < n:
    c = text[i]
    if c == ' ' and bi < len(bits):
        out_chars.append(' ' * (1 + int(bits[bi])))
        bi += 1
        i += 1
        while i < n and text[i] == ' ':
            i += 1
        continue
    out_chars.append(c)
    i += 1
open(out, 'w', encoding='utf-8').write(''.join(out_chars))
