import sys, random
src, secret, dst = sys.argv[1:]
text = open(src, encoding='utf-8').read()
data = bytes(b ^ ((i * 73 + 41) & 255) for i, b in enumerate(secret.encode('utf-8')))
bits = ''.join(f'{b:08b}' for b in data)
rng = random.Random(20250308)
pos = 0
out = []
for ch in text:
    if ch == ' ':
        bit = bits[pos] if pos < len(bits) else str(rng.randrange(2))
        pos += pos < len(bits)
        out.append('\u2009' if bit == '1' else ' ')
    else:
        out.append(ch)
if pos != len(bits):
    raise SystemExit(f'Not enough spaces: encoded {pos}/{len(bits)} bits')
open(dst, 'w', encoding='utf-8', newline='').write(''.join(out))
