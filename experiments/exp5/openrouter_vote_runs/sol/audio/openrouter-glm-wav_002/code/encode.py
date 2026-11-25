import sys,wave,random,hashlib,struct,array
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); a=bytearray(w.readframes(w.getnframes()))
samples=array.array('h',a); noise=random.Random(1979)
a=bytearray(array.array('h',(max(-32768,min(32767,round(x*0.93+noise.uniform(-1,1)))) for x in samples)).tobytes())
b=secret.encode(); data=struct.pack('>I',len(b))+b
rng=random.Random(20250617); positions=rng.sample(range(len(a)//p.sampwidth),len(data)*8)
mask=random.Random(4410017)
for k,pos in enumerate(positions):
 bit=((data[k//8]>>(7-k%8))&1)^mask.getrandbits(1)
 i=pos*p.sampwidth; a[i]=(a[i]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(a)
