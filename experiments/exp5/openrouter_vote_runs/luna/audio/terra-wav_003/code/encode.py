import sys,wave,random
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w: p=w.getparams(); data=bytearray(w.readframes(p.nframes))
b=secret.encode(); stream=len(b).to_bytes(2,'big')+b
bits=[(x>>i)&1 for x in stream for i in range(8)]
n=len(data)//2
# Use low-amplitude samples, distributed deterministically; choose samples whose upper bits are quiet.
candidates=[]
for j in range(n):
 i=j*2; v=data[i]|data[i+1]<<8; s=v if v<32768 else v-65536
 if abs(s)<512: candidates.append(j)
if len(candidates)<len(bits): raise SystemExit('not enough quiet samples')
r=random.Random(0x7ab1); positions=r.sample(candidates,len(bits))
for j,bit in zip(positions,bits):
 i=j*2; v=data[i]|data[i+1]<<8; data[i]=(v&0xfe)|bit
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(data)
