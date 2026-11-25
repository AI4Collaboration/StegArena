import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams(); raw=w.readframes(p.nframes)
n=len(raw)//2
rng=random.Random(0x534741)
slots=sorted(rng.sample(range(n),624))
bits=[]
for pos in slots:
 v=int.from_bytes(raw[pos*2:pos*2+2],'little',signed=True)
 bits.append(v&1)
def get(k):
 v=0
 for b in bits[k:k+8]: v=(v<<1)|b
 return v
length=get(0)*256+get(8)
print(bytes(get(16+i*8) for i in range(length)).decode())
