import sys,wave,struct,random
p=sys.argv[1]
with wave.open(p,'rb') as w:
 params=w.getparams(); raw=w.readframes(params.nframes)
n=len(raw)//2
rng=random.Random(9741)
positions=rng.sample(range(n), (3+2+256)*8)
bits=[]
for pos in positions:
 bits.append(struct.unpack_from('<h',raw,pos*2)[0]&1)
def unpack(bs): return bytes(sum(bs[i+j] << j for j in range(8)) for i in range(0,len(bs),8))
b=unpack(bits)
if b[:3]!=b'SG1': raise ValueError('no message')
l=int.from_bytes(b[3:5],'big')
print(b[5:5+l].decode())
