import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(f'{b:08b}' for b in data) + '0'*8  # terminator

res = []
bi = 0
for ch in text:
    if ch == 'о' and bi < len(bits):  # Cyrillic o
        res.append('o' if bits[bi] == '1' else 'о')  # Latin o for 1
        bi += 1
    else:
        res.append(ch)
assert bi == len(bits), (bi, len(bits))
open(out, 'w', encoding='utf-8').write(''.join(res))
