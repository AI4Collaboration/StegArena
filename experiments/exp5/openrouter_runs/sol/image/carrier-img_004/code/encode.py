import sys
from common import *
c,w,h,p=read(sys.argv[1]); data=sys.argv[2].encode();data=len(data).to_bytes(2,'big')+data
assert len(data)*8<=8192
payload=bytes(a^b for a,b in zip(data,mask(len(data))))
for i,pos in enumerate(positions(len(p))[:len(payload)*8]):p[pos]=(p[pos]&254)|((payload[i//8]>>(7-i%8))&1)
write(sys.argv[3],c,w,h,p)
