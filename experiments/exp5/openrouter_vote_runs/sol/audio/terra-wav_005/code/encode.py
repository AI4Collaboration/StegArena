import sys,wave,random,struct,hashlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); a=bytearray(w.readframes(min(w.getnframes(),441000)))
b=secret.encode(); payload=struct.pack('>I',len(b))+b
payload=bytes(x^y for x,y in zip(payload,hashlib.shake_256(b'audio-dither').digest(len(payload))))
positions=random.Random(982341).sample(range(len(a)//2),8192)
for i,pos in enumerate(positions[:len(payload)*8]):
 bit=(payload[i//8]>>(7-i%8))&1
 a[pos*2]=(a[pos*2]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(a)
