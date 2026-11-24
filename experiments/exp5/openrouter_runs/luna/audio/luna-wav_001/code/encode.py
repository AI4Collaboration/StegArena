import sys,wave,random
src,secret,dst=sys.argv[1:]
b=secret.encode(); bits=''.join(f'{x:08b}' for x in len(b).to_bytes(2,'big')+b)
with wave.open(src,'rb') as w:
 p=w.getparams(); raw=bytearray(w.readframes(p.nframes))
 if p.sampwidth!=2: raise ValueError('expected 16-bit PCM')
 ns=len(raw)//2
 r=random.Random(0x51a7c0de)
 positions=r.sample(range(ns),ns)[:len(bits)]
 for pos,bit in zip(positions,bits):
  i=pos*2; x=int.from_bytes(raw[i:i+2],'little',signed=True); x=(x&~1)|int(bit); raw[i:i+2]=x.to_bytes(2,'little',signed=True)
 with wave.open(dst,'wb') as o:o.setparams(p);o.writeframes(raw)
