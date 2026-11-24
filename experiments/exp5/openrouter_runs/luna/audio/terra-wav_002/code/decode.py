import sys,wave,random
p=sys.argv[1]
with wave.open(p,'rb') as w:
    n=w.getnframes()*w.getnchannels(); d=w.readframes(w.getnframes())
r=random.Random(0x51A7E); pos=r.sample(range(n),82*8)
bits=[]
for x in pos:
    bits.append(d[x*2]&1)
out=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
length=int.from_bytes(out[:2],'big')
raw=out[2:2+length]
print('flag{'+raw.hex()+'}')
