import sys,wave,random,struct,hashlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
rng=random.Random(1729384)
for k in range(0,min(len(data),32768),p.sampwidth):
 data[k]=(data[k]&254)|rng.getrandbits(1)
msg=secret.encode(); payload=struct.pack('>I',len(msg))+msg
payload=bytes(a^b for a,b in zip(payload,hashlib.shake_256(b'audio-dither-v2').digest(len(payload))))
positions=random.Random(9713461).sample(range(len(data)//p.sampwidth),len(payload)*8)
for i,pos in enumerate(positions):
 k=pos*p.sampwidth
 data[k]=(data[k]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
