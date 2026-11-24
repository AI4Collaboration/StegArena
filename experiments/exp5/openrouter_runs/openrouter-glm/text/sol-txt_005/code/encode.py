import re, sys, random
inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
data = open(inp, 'rb').read()
sec = secret.encode('utf-8')
bits = [(len(sec) >> i) & 1 for i in range(8)]
for b in sec:
    for i in range(8):
        bits.append((b >> i) & 1)
# keystream
rng = random.Random(20240517)
bits = [b ^ rng.getrandbits(1) for b in bits]
lines = data.split(b'\n')
idx = 0
res = []
for l in lines:
    m = re.search(rb'[ \t]+$', l)
    if m and idx < len(bits):
        ws = m.group()
        n = min(len(ws), len(bits) - idx)
        new = bytes((9 if bits[idx+j] else 32) for j in range(n)) + ws[n:]
        idx += n
        l = l[:m.start()] + new
    res.append(l)
if idx < len(bits):
    sys.exit("not enough whitespace capacity")
open(outp, 'wb').write(b'\n'.join(res))
