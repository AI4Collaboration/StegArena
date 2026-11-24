import sys,struct,random
from pngutil import read,write
src,secret,dst=sys.argv[1:]; payload=secret.encode(); assert len(payload)<65536
payload=struct.pack('>H',len(payload))+payload
chunks,w,h,p,filters=read(src)
r=random.Random(79653943); positions=[]
while len(positions)<len(payload)*8:
 pos=r.randrange(len(p))
 if pos not in positions: positions.append(pos)
for i,pos in enumerate(positions):
 bit=(payload[i//8]>>(7-i%8))&1; p[pos]=(p[pos]&254)|bit
write(dst,[(t,v) for t,v in chunks if t != b'caBX'],w,h,p,filters)
