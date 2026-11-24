import sys,random
from pngutil import read,write
p,w,h,c,f=read(sys.argv[1]); s=sys.argv[2].encode(); payload=len(s).to_bytes(2,'big')+s
positions=random.Random(714925).sample(range(len(p)),len(payload)*8)
for i,pos in enumerate(positions):p[pos]=(p[pos]&254)|((payload[i//8]>>(7-i%8))&1)
write(sys.argv[3],p,w,h,c,f)
