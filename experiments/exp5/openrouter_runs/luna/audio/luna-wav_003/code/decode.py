import sys,wave,random
with wave.open(sys.argv[1],'rb') as w: d=w.readframes(w.getnframes())
n=len(d)//2;r=random.Random(0x8f72a3);pos=sorted(r.sample(range(n),4096))
bits=[int.from_bytes(d[2*j:2*j+2],'little',signed=True)&1 for j in pos]
length=0
for b in bits[:32]: length=(length<<1)|b
raw=bytearray()
for z in range(32,32+length*8,8):
 v=0
 for bit in bits[z:z+8]: v=(v<<1)|bit
 raw.append(v)
print(raw.decode())
