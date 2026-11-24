import sys
from encode import load,positions
_,data,*_=load(sys.argv[1]); ps=positions(len(data))
def byte(i):
 v=0
 for p in ps[i*8:i*8+8]:v=(v<<1)|(data[p]&1)
 return v
n=byte(0)*256+byte(1)
print(bytes(byte(i) for i in range(2,n+2)).decode())
