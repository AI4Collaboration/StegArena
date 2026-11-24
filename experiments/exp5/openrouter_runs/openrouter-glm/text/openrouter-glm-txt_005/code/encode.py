import sys, zlib
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
data = open(inp, encoding='utf-8').read()
payload = zlib.compress(secret.encode('utf-8'), 9)
bits = ''.join(f'{b:08b}' for b in payload) + '0'*8
chars = list(data)
n = 0
for i, c in enumerate(chars):
    if c == 'о' and n < len(bits):
        if bits[n] == '1':
            chars[i] = 'а'  # visually similar Cyrillic letter
        n += 1
assert n >= len(bits)
open(out, 'w', encoding='utf-8').write(''.join(chars))
