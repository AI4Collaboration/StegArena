import sys
from common import read_png,indices
w,h,pix,chunks=read_png(sys.argv[1]); it=indices(len(pix))
def byte():
 v=0
 for _ in range(8): v=(v<<1)|(pix[next(it)]&1)
 return v
n=(byte()<<8)|byte(); print(bytes(byte() for _ in range(n)).decode())
