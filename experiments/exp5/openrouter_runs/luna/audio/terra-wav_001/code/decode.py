import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
n=len(raw)//2
# supplied secret length fixed; payload utf-8 length 71
L=70*8
inds=random.Random(781923).sample(range(n),L)
bits=[]
for idx in inds: bits.append(struct.unpack_from('<H',raw,idx*2)[0]>>1&1)
out=bytes(sum(bits[j+i] << i for i in range(8)) for j in range(0,L,8))
print(out.decode())
