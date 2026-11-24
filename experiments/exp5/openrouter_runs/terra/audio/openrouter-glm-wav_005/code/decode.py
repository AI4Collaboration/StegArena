import sys, wave, random
with wave.open(sys.argv[1],'rb') as w:
    if w.getsampwidth()!=2: raise ValueError('expected 16-bit PCM')
    data=w.readframes(w.getnframes())
# random.sample's output depends on requested sample size, so regenerate once length is known.
# Instead use a fixed maximum sequence of positions for both header and payload.
rng=random.Random(82933109)
# See encoder: sample size affects the algorithm for large requests only; for our sizes it uses the same algorithm.
header=rng.sample(range(len(data)//2),16)
n=int(''.join(str(data[2*p]&1) for p in header),2)
rng=random.Random(82933109)
pos=rng.sample(range(len(data)//2),16+8*n)
bits=''.join(str(data[2*p]&1) for p in pos[16:])
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode('utf-8'))
