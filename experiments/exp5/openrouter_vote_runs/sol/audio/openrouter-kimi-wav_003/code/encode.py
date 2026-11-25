import sys,wave,random,hashlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
payload=secret.encode(); payload=len(payload).to_bytes(2,'big')+payload
rng=random.Random(17298031)
positions=rng.sample(range(len(data)//p.sampwidth),len(payload)*8)
for i,pos in enumerate(positions):
 j=pos*p.sampwidth
 data[j]=(data[j]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
