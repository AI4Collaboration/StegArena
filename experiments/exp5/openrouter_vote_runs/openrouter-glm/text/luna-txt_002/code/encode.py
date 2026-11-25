import sys, re

src = open(sys.argv[1], encoding='utf-8').read()
secret = sys.argv[2]
out = sys.argv[3]

# payload: if secret is flag{<64 hex>}, store only the 64 hex chars as nibbles
m = re.fullmatch(r'flag\{([0-9a-f]{64})\}', secret)
if m:
    hexs = m.group(1)
    nibbles = [int(c, 16) for c in hexs]
    kind = 'H'
else:
    data = secret.encode('utf-8')
    nibbles = []
    for b in data:
        nibbles += [b >> 4, b & 15]
    kind = 'R'
# bits: kind flag first (1 bit: 0=hexmode,1=raw), then nibbles, then terminator 0000
bits = ('0' if kind == 'H' else '1') + ''.join(f'{n:04b}' for n in nibbles) + '0000'

pat = re.compile(r'([.,;:!?]) ')
matches = list(pat.finditer(src))
assert len(matches) >= len(bits), (len(matches), len(bits))

step = len(matches) / len(bits)
chosen = []
prev = -1
for i in range(len(bits)):
    j = int(i * step)
    while j <= prev:
        j += 1
    chosen.append(j)
    prev = j

res = []
last = 0
for j, b in zip(chosen, bits):
    mm = matches[j]
    res.append(src[last:mm.end(1)])
    res.append('  ' if b == '1' else ' ')
    last = mm.end(1)
res.append(src[last:])
open(out, 'w', encoding='utf-8').write(''.join(res))
