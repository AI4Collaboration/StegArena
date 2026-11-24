import sys,random
from pngutil import read
_,rows,_,_=read(sys.argv[1]); rng=random.Random(879143)
# sample uses same prefix for small sample sizes in this large population
positions=rng.sample(range(len(rows)*len(rows[0])),4096)
def byte(i):
 v=0
 for p in positions[i*8:i*8+8]:
  y,x=divmod(p,len(rows[0]));v=(v<<1)|(rows[y][x]&1)
 return v
n=byte(0)*256+byte(1)
print(bytes(byte(i) for i in range(2,n+2)).decode())
