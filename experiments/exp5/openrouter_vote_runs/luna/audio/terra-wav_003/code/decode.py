import sys,wave,random
with wave.open(sys.argv[1],'rb') as w: p=w.getparams(); data=w.readframes(p.nframes)
n=len(data)//2; cand=[]
for j in range(n):
 i=2*j; v=data[i]|data[i+1]<<8; s=v if v<32768 else v-65536
 if abs(s)<512: cand.append(j)
def get(pos):
 return bytes(sum(((data[2*pos[k+i]]&1)<<i) for i in range(8)) for k in range(0,len(pos),8))
r=random.Random(0x7ab1); pos=r.sample(cand,16); length=int.from_bytes(get(pos),'big')
r=random.Random(0x7ab1); pos=r.sample(cand,(length+2)*8); print(get(pos)[2:].decode())
