import sys,wave,random
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); b=bytearray(w.readframes(w.getnframes()))
if p.sampwidth!=2: raise ValueError('requires 16-bit PCM')
data=secret.encode(); data=len(data).to_bytes(2,'big')+data
bits=[(x>>i)&1 for x in data for i in range(7,-1,-1)]
n=len(b)//2; r=random.Random(0x51A7E); positions=list(range(n)); r.shuffle(positions)
for j,bit in zip(positions,bits):
 k=j*2; v=int.from_bytes(b[k:k+2],'little',signed=True); b[k:k+2]=((v&~1)|bit).to_bytes(2,'little',signed=True)
with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(b)
