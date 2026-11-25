import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
# compress flag{<64 hex>} to marker + 32 raw bytes
m = re.fullmatch(r'flag\{([0-9a-f]{64})\}', secret)
if m:
    payload = b'\x01' + bytes.fromhex(m.group(1))
else:
    payload = b'\x00' + secret.encode('utf-8')
n = int.from_bytes(payload, 'big')
lines = open(inp, encoding='utf-8').read().split('\n')
L = len(lines)
B = 5
mask = (1 << B) - 1
chunks = []
while n:
    chunks.append(n & mask)
    n >>= B
if len(chunks) > L:
    raise SystemExit("payload too large")
while len(chunks) < L:
    chunks.append(0)
for i, c in enumerate(chunks):
    lines[i] = lines[i] + ' ' * c
open(out, 'w', encoding='utf-8').write('\n'.join(lines))
