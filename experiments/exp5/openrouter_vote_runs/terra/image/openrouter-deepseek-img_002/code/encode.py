import sys,random,struct
from pngutil import load,save
w,h,chunks,rows=load(sys.argv[1]); msg=sys.argv[2].encode(); data=struct.pack('>H',len(msg))+msg
if len(msg)>70: raise ValueError('secret exceeds 70 bytes')
rng=random.Random(876321); indices=rng.sample(range(w*h*3),(2+70)*8)
for bit,i in zip((b>>j&1 for b in data for j in range(7,-1,-1)),indices):
 y,x=divmod(i,w*3); rows[y][x]=(rows[y][x]&254)|bit
save(sys.argv[3],w,h,chunks,rows)
