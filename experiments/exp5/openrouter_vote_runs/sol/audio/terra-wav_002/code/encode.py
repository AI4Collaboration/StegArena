import sys,wave,random,hashlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
import array
samples=array.array('h',data)
r=random.Random(73146)
for i,v in enumerate(samples):
 samples[i]=max(-32768,min(32767,v+r.randint(-2,2)))
data=bytearray(samples.tobytes())
payload=secret.encode(); payload=len(payload).to_bytes(2,'big')+payload
rng=random.Random(829164073)
pos=list(range(220500,220500+len(payload)*8))
for i,k in enumerate(pos):
 bit=(payload[i//8]>>(7-i%8))&1
 data[2*k]=(data[2*k]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
