import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
    data=w.readframes(w.getnframes())
# Sampling must use the same total requested count: infer length from a fixed
# initial sample sequence instead, as random.sample prefixes depend on count.
rng=random.Random(82619437)
# For sparse samples Python's sample uses the same selection path for both sizes.
positions=rng.sample(range(len(data)//2),32)
n=0
for p in positions: n=(n<<1)|(data[2*p]&1)
if n>100000: raise ValueError('Invalid payload length')
rng=random.Random(82619437)
positions=rng.sample(range(len(data)//2),(n+4)*8)
out=bytearray()
for j in range(0,len(positions),8):
    v=0
    for p in positions[j:j+8]: v=(v<<1)|(data[2*p]&1)
    out.append(v)
print(out[4:].decode())
