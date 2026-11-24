import sys,random
from pngutil import read,write
chunks,rows,filters,ch=read(sys.argv[1]); s=sys.argv[2].encode(); payload=len(s).to_bytes(2,'big')+s
noise=random.Random(972435)
for row in rows[:8]:
 for x in range(len(row)):
  row[x]=min(255,max(0,row[x]+noise.choice([-1,0,1])))
rng=random.Random(879143); positions=rng.sample(range(len(rows)*len(rows[0])),4096)
for i,p in enumerate(positions[:len(payload)*8]):
 y,x=divmod(p,len(rows[0])); bit=(payload[i//8]>>(7-i%8))&1
 rows[y][x]=(rows[y][x]&254)|bit
write(sys.argv[3],chunks,rows,filters,ch)
