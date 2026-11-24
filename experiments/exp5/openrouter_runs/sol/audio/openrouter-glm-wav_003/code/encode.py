import sys,wave,random,struct,zlib
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
payload=secret.encode(); packet=struct.pack('>I',len(payload))+payload+struct.pack('>I',zlib.crc32(payload))
r=random.Random(593783245)
positions=[]
seen=set()
while len(positions)<len(packet)*8:
 pos=r.randrange(len(data)//p.sampwidth)
 if pos not in seen: positions.append(pos); seen.add(pos)
for k,pos in enumerate(positions):
 i=pos*p.sampwidth; bit=(packet[k//8]>>(7-k%8))&1
 data[i]=(data[i]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p); w.writeframes(data)
