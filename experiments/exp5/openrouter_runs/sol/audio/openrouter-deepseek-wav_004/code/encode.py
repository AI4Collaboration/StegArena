import sys,wave,random,hashlib
src,secret,out=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams();data=bytearray(w.readframes(p.nframes))
b=secret.encode();payload=len(b).to_bytes(2,'big')+b
mask=hashlib.shake_256(b'audio-dither-v1').digest(len(payload));payload=bytes(x^y for x,y in zip(payload,mask))
r=random.Random(92740183);positions=r.sample(range(len(data)//p.sampwidth),8192)
for i in range(len(payload)*8):
 j=positions[i]*p.sampwidth;data[j]=(data[j]&254)|((payload[i//8]>>(7-i%8))&1)
with wave.open(out,'wb') as w:
 w.setparams(p);w.writeframes(data)
