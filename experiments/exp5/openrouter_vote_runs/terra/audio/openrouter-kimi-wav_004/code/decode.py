import sys, wave, random
with wave.open(sys.argv[1],'rb') as f:
    params=f.getparams(); samples=f.readframes(f.getnframes())
if params.sampwidth != 2: raise ValueError('16-bit PCM required')
positions=random.Random(783452109).sample(range(len(samples)//2),16)
length=0
for p in positions: length=(length<<1)|(samples[2*p]&1)
if (length+2)*8>len(samples)//2: raise ValueError('invalid payload')
positions=random.Random(783452109).sample(range(len(samples)//2),(length+2)*8)
out=bytearray()
for k in range(16,len(positions),8):
    b=0
    for p in positions[k:k+8]: b=(b<<1)|(samples[2*p]&1)
    out.append(b)
print(out.decode('utf-8'))
