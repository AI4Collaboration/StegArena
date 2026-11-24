import sys,wave,hashlib,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
payload=secret.encode(); payload=struct.pack('>I',len(payload))+payload
rng=random.Random(5318757)
positions=rng.sample(range(len(data)//2),len(payload)*8)
for i,pos in enumerate(positions):
 data[2*pos]=(data[2*pos]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
