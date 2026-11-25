import sys,zlib
from pngutil import read
_,_,_,filters,_=read(sys.argv[1]);bits=[int(f==1) for f in filters]
def byte(i):return sum(bits[i+j]<<(7-j) for j in range(8))
n=byte(0); print(zlib.decompress(bytes(byte(i) for i in range(8,8*(n+1),8))).decode())
