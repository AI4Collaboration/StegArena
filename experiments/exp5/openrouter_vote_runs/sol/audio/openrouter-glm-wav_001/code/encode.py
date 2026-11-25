import sys,wave,random,struct,zlib,array,secrets
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
samples=array.array('h',data)
noise=random.Random(secrets.randbits(128))
for j,x in enumerate(samples):
 samples[j]=max(-32768,min(32767,round(x*0.65+noise.triangular(-4,4)) ))
data=bytearray(samples.tobytes())
s=secret.encode(); msg=struct.pack('>I',len(s))+s+struct.pack('>I',zlib.crc32(s))
r=random.Random(783418221)
indices=r.sample(range(len(data)//2),len(msg)*8)
for k,i in enumerate(indices):
 bit=(msg[k//8]>>(7-k%8))&1
 data[2*i]=(data[2*i]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
