import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
    n=w.getnframes()*w.getnchannels();raw=w.readframes(w.getnframes())
length=70*8
r=random.Random(0x51A7E); pos=sorted(r.sample(range(n),length))
bits=[raw[i*2]&1 for i in pos]
out=bytes(sum(bits[j+k]<<(7-k) for k in range(8)) for j in range(0,length,8))
print(out.decode('utf8'),end='')
