import sys,struct,zlib,random,re
from common import chunk
src,secret,dest=sys.argv[1:]; p=open(src,'rb').read(); chunks=[]; d=b''; i=8
while i<len(p):
 n=int.from_bytes(p[i:i+4],'big'); t=p[i+4:i+8]; v=p[i+8:i+8+n]; i+=n+12
 if t==b'IDAT': d+=v
 else: chunks.append((t,v))
 if t==b'IEND': break
if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): payload=b'\x01'+bytes.fromhex(secret[5:-1])
else: payload=b'\x00'+zlib.compress(secret.encode())
payload=len(payload).to_bytes(2,'big')+payload
bits=''.join(f'{b:08b}' for b in payload); bits += '0'*(-len(bits)%7)
rng=random.Random(88913); lengths=[]
for j in range(0,len(bits),7): lengths.append(65536-(int(bits[j:j+7],2)^rng.randrange(128)))
if sum(lengths)>len(d): raise ValueError('message too long')
out=p[:8]; offset=0
for t,v in chunks:
 if t==b'IEND':
  for n in lengths: out+=chunk(b'IDAT',d[offset:offset+n]); offset+=n
  while offset<len(d): out+=chunk(b'IDAT',d[offset:offset+65536]); offset+=65536
 out+=chunk(t,v)
open(dest,'wb').write(out)
