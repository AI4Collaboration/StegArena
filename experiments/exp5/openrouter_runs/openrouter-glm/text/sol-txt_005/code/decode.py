import re, sys, random
data = open(sys.argv[1], 'rb').read()
raw = []
for l in data.split(b'\n'):
    m = re.search(rb'[ \t]+$', l)
    if m:
        for c in m.group():
            raw.append(1 if c == 9 else 0)
rng = random.Random(20240517)
bits = [b ^ rng.getrandbits(1) for b in raw]
def val(a):
    v = 0
    for i, b in enumerate(a): v |= b << i
    return v
n = val(bits[:8])
sec = bytes(val(bits[8+8*i:16+8*i]) for i in range(n))
print(sec.decode('utf-8'))
