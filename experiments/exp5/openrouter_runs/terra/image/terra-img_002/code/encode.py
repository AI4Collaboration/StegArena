import sys,struct,random
from pngutil import read,write,positions
src,secret,dst=sys.argv[1:]; msg=secret.encode(); assert len(msg)<65536
rng=random.Random(718324)
payload=struct.pack('>H',len(msg))+bytes(x ^ rng.randrange(256) for x in msg)
w,h,p,fs,ch=read(src)
# Restore the LSBs at the beginning, which contain pre-existing embedded text.
clean_rng=random.Random(41751)
for i in range(600): p[i]=(p[i]&254)|clean_rng.randrange(2)
for i,bit in zip(positions(len(p),len(payload)*8), (b>>s&1 for b in payload for s in range(7,-1,-1))): p[i]=(p[i]&254)|bit
write(dst,w,h,p,fs,ch)
