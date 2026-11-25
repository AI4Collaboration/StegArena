import sys,wave,random
with wave.open(sys.argv[1],'rb') as f:
 n=f.getnframes()*f.getnchannels(); raw=f.readframes(f.getnframes())
rng=random.Random(628014); positions=sorted(rng.sample(range(n),560))
bits=[int.from_bytes(raw[j*2:j*2+2],'little',signed=True)&1 for j in positions]
print(bytes(sum(bits[j+k]<<k for k in range(8)) for j in range(0,560,8)).decode())
