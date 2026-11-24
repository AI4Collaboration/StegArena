import sys,random,struct
from pngutil import load,save
w,h,p=load(sys.argv[1]); msg=sys.argv[2].encode(); data=struct.pack('>H',len(msg))+msg
clean=random.Random(6634254)
for i in range(600): p[i]=(p[i]&254)|clean.randrange(2)
rng=random.Random(91740142); used=set(range(600))
for i in range(len(data)*8):
 pos=rng.randrange(len(p))
 while pos in used: pos=rng.randrange(len(p))
 used.add(pos); p[pos]=(p[pos]&254)|((data[i//8]>>(7-i%8))&1)
save(sys.argv[3],w,h,p)
