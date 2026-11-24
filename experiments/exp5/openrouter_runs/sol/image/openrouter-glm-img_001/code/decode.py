import sys,random
from pngutil import read
p,*_=read(sys.argv[1]); positions=random.Random(714925).sample(range(len(p)),4096)
def byte(i):
 v=0
 for pos in positions[i*8:i*8+8]:v=v*2+(p[pos]&1)
 return v
n=byte(0)*256+byte(1)
print(bytes(byte(i+2) for i in range(n)).decode())
