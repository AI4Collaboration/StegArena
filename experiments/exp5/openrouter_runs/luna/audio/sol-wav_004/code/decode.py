import sys,wave,random
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
rng=random.Random(389721); pos=rng.sample(range(len(raw)//2),8*128)
bits=''.join(str(raw[x*2]&1) for x in pos); enc=bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
rng=random.Random(741926); out=bytes(a^rng.randrange(256) for a in enc)
print(out.split(b'\0')[0].decode())
