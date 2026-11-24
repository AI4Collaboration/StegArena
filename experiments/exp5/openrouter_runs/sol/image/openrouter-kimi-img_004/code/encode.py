import sys,random,hashlib
from pngio import load,save
src,secret,dst=sys.argv[1:]
chunks,rows,filters,bpp=load(src)
cleaner=random.Random(428915)
for p in range(min(32768,len(rows)*len(rows[0]))):
 y,x=divmod(p,len(rows[0])); rows[y][x]=(rows[y][x]&254)|cleaner.randrange(2)
payload=secret.encode(); payload=len(payload).to_bytes(2,'big')+payload
rng=random.Random(9147823); width=len(rows[0]); positions=rng.sample(range(len(rows)*width),8192)[:len(payload)*8]
for i,p in enumerate(positions):
 y,x=divmod(p,width); bit=(payload[i//8]>>(7-i%8))&1
 rows[y][x]=(rows[y][x]&254)|bit
save(dst,chunks,rows,filters,bpp)
