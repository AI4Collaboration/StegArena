import sys,struct,zlib,random,binascii
src,secret,dst=sys.argv[1:]
b=open(src,'rb').read();p=8;chunks=[];compressed=b''
while p<len(b):
 n=int.from_bytes(b[p:p+4],'big');t=b[p+4:p+8];d=b[p+8:p+8+n];chunks.append((t,d));p+=12+n
 if t==b'IDAT':compressed+=d
raw=bytearray(zlib.decompress(compressed))
w=int.from_bytes(chunks[0][1][:4],'big');stride=w*3+1
positions=random.Random(719083).sample(range(len(raw)),8192)
positions=[p for p in positions if p%stride!=0]
msg=secret.encode();payload=len(msg).to_bytes(2,'big')+msg
for p,bit in zip(positions,[(v>>i)&1 for v in payload for i in range(7,-1,-1)]):raw[p]=(raw[p]&254)|bit
compressed=zlib.compress(raw,6)
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)
out=b[:8];done=False
for t,d in chunks:
 if t==b'IDAT':
  if done:continue
  d=compressed;done=True
 out+=chunk(t,d)
open(dst,'wb').write(out)
