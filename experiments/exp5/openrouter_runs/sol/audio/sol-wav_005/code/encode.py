import sys,wave,random,struct,zlib,os
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
 p=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
# Refresh the least significant bit plane to remove pre-existing payloads.
noise=os.urandom(len(data)//2)
for j,b in enumerate(noise):
 v=int.from_bytes(data[2*j:2*j+2], 'little', signed=True)
 data[2*j]=(data[2*j]&254)|((b&1) if abs(v)>32 else 0)
payload=secret.encode(); packet=struct.pack('>I',len(payload))+payload+struct.pack('>I',zlib.crc32(payload))
r=random.Random(719382417)
positions=r.sample(range(len(data)//2),len(packet)*8)
for i,pos in enumerate(positions):
 bit=(packet[i//8]>>(7-i%8))&1
 idx=pos*2
 data[idx]=(data[idx]&254)|bit
with wave.open(dst,'wb') as w:
 w.setparams(p);w.writeframes(data)
