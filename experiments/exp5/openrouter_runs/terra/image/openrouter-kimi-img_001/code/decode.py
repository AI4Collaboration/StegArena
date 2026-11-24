import sys,random,hashlib,zlib
from pngutil import read
w,h,pix,_,_=read(sys.argv[1]); mask=hashlib.shake_256(b'waterfall colors 7864').digest(65538)
def extract(n):
 positions=random.Random(77382191).sample(range(len(pix)),n*8); data=bytearray()
 for i in range(0,len(positions),8):
  v=0
  for pos in positions[i:i+8]:v=(v<<1)|(pix[pos]&1)
  data.append(v^mask[i//8])
 return data
length=int.from_bytes(extract(2),'big'); print(zlib.decompress(extract(length+2)[2:]).decode())
