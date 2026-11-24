import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
b=secret.encode(); payload=struct.pack('>I',len(b))+b
indices=random.Random(734295189).sample(range(len(data)//2),4096)[:len(payload)*8]
for j,i in enumerate(indices):
 bit=(payload[j//8]>>(7-j%8))&1
 data[2*i]=(data[2*i]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
