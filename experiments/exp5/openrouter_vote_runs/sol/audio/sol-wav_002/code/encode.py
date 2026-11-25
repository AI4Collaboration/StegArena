import sys,wave,random,struct,audioop
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
data=audioop.tomono(data,2,0.5,0.5)
data=bytearray(audioop.ratecv(data,2,1,p.framerate,8000,None)[0])
p=p._replace(nchannels=1,framerate=8000,nframes=len(data)//2)
b=bytes.fromhex(secret[5:-1]); payload=struct.pack('>I',len(b))+b
r=random.Random(593922)
pos=[]
seen=set()
while len(pos)<len(payload)*8:
 k=r.randrange(len(data)//p.sampwidth)
 if k not in seen: seen.add(k); pos.append(k)
for i,k in enumerate(pos):
 j=k*p.sampwidth
 data[j]=(data[j]&254)|(((payload[i//8]>>(7-i%8))&1))
with wave.open(dst,'wb') as w:
 w.setparams(p); w.writeframes(data)
