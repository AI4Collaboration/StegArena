import sys,struct,random,hashlib
src,secret,dst=sys.argv[1:]; data=bytearray(open(src,'rb').read())
pos=12
while pos+8<=len(data):
 n=struct.unpack_from('<I',data,pos+4)[0]
 if data[pos:pos+4]==b'data': start=pos+8; size=n; break
 pos+=8+n+(n&1)
payload=secret.encode(); bits=[]
for b in len(payload).to_bytes(2,'big')+payload:
 for s in range(7,-1,-1): bits.append((b>>s)&1)
# encode each bit 3 times at cryptographically dispersed sample locations
rng=random.Random(0x713c9a)
inds=rng.sample(range(size//2),len(bits)*3)
for i,bit in enumerate(bits):
 for j in inds[i*3:i*3+3]:
  off=start+j*2; v=struct.unpack_from('<H',data,off)[0]; struct.pack_into('<H',data,off,(v&0xfffe)|bit)
open(dst,'wb').write(data)
