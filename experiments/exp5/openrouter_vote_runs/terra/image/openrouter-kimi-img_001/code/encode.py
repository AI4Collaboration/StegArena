import sys,struct,zlib,re
from common import read,write,positions
inp,secret,out=sys.argv[1:]; m=re.fullmatch(r'([a-zA-Z0-9_]{1,32})\{([0-9a-f]+)\}',secret)
if m and len(m[2])%2==0:
 prefix=m[1].encode(); payload=b'\1'+bytes([len(prefix)])+prefix+bytes.fromhex(m[2])
else: payload=b'\0'+zlib.compress(secret.encode())
payload=struct.pack('>H',len(payload))+payload
w,h,chunks,rows=read(inp)
bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
bits += [0]*((-len(bits))%12)
ps=positions(w,h,(len(bits)//12)*4095)
for group in range(len(bits)//12):
 syndrome=0
 for j,p in enumerate(ps[group*4095:group*4095+4095],1):
  y,x=divmod(p,w*3)
  if rows[y][x]&1: syndrome ^= j
 target=0
 for bit in bits[group*12:group*12+12]: target=(target<<1)|bit
 change=syndrome^target
 if change:
  p=ps[group*4095+change-1]; y,x=divmod(p,w*3);rows[y][x]^=1
write(out,w,h,chunks,rows)
