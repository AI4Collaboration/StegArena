import sys,wave,random,hashlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(p.nframes))
payload=secret.encode(); payload=len(payload).to_bytes(4,'big')+payload
rng=random.Random(84927103)
positions=[]
seen=set()
while len(positions)<len(payload)*8:
 pos=rng.randrange(len(data)//p.sampwidth)
 if pos not in seen: positions.append(pos);seen.add(pos)
for j,pos in enumerate(positions):
 i=pos*p.sampwidth
 data[i]=(data[i]&254)|((payload[j//8]>>(7-j%8))&1)
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
