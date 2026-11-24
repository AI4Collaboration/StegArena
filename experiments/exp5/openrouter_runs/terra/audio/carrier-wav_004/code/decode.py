import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('16-bit PCM required')
    data=w.readframes(w.getnframes())
r=random.Random(918273645)
# sample's prefix depends on requested sample size, so use the exact fixed-size
# permutation via independent pseudorandom draws instead.
# Length is stored at fixed positions, followed by fixed-capacity payload.
positions=r.sample(range(len(data)//2), 16)
length=0
for p in positions: length=(length<<1)|(data[2*p]&1)
positions=random.Random(918273645).sample(range(len(data)//2), (length+2)*8)
out=bytearray()
for i in range(16,len(positions),8):
    b=0
    for p in positions[i:i+8]: b=(b<<1)|(data[2*p]&1)
    out.append(b)
print(out.decode())
