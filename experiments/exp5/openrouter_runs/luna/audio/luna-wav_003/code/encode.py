import sys,wave,random
inp,secret,out=sys.argv[1:]
b=secret.encode(); payload=len(b).to_bytes(4,'big')+b
with wave.open(inp,'rb') as w: p=w.getparams(); d=bytearray(w.readframes(p.nframes))
assert p.sampwidth==2
bits=[(x>>i)&1 for x in payload for i in range(7,-1,-1)]
# deterministic dispersed positions over 16-bit samples, retain sample sign/magnitude
r=random.Random(0x8f72a3); n=len(d)//2
pos=sorted(r.sample(range(n),4096))[:len(bits)]
for j,bit in zip(pos,bits):
 k=2*j; v=int.from_bytes(d[k:k+2],'little',signed=True); v=(v&~1)|bit; d[k:k+2]=v.to_bytes(2,'little',signed=True)
with wave.open(out,'wb') as w: w.setparams(p); w.writeframes(d)
