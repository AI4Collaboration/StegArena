import sys,wave,random,hashlib,audioop
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); a=bytearray(w.readframes(w.getnframes()))
a=audioop.tomono(a,2,0.5,0.5)
a,_=audioop.ratecv(a,2,1,p.framerate,22050,None)
a=bytearray(a)
p=(1,2,22050,len(a)//2,'NONE','not compressed')
b=secret.encode(); msg=len(b).to_bytes(2,'big')+b
mask=random.Random(37593845); msg=bytes(v^mask.randrange(256) for v in msg)
pos=random.Random(92853170).sample(range(len(a)//2),len(msg)*8)
for i,k in enumerate(pos):
 bit=(msg[i//8]>>(7-i%8))&1
 a[k*2]=(a[k*2]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(a)
