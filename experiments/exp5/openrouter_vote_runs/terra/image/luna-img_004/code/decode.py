import sys
from pngutil import read,indices
_,_,_,pix,_=read(sys.argv[1]); ix=indices(len(pix))
def byte():
 v=0
 for _ in range(8): v=(v<<1)|(pix[next(ix)]&1)
 return v
mode=byte()
if mode==0: print('flag{'+bytes(byte() for _ in range(32)).hex()+'}')
else:
 n=byte()*256+byte(); assert n<=1021
 print(bytes(byte() for _ in range(n)).decode())
