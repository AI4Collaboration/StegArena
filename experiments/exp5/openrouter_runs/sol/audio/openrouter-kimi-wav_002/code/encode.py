import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
payload=secret.encode(); packet=struct.pack('>I',len(payload))+payload
rng=random.Random(619275301)
locations=rng.sample(range(len(data)//2),len(packet)*8)
for i,loc in enumerate(locations):
 bit=(packet[i//8]>>(7-i%8))&1
 data[2*loc]=(data[2*loc]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p); w.writeframes(data)
