import sys,random,zlib,hashlib
from pngutil import read,write
w,h,pix,filters,chunks=read(sys.argv[1]); secret=sys.argv[2].encode(); packed=zlib.compress(secret,9); data=len(packed).to_bytes(2,'big')+packed
mask=hashlib.shake_256(b'waterfall colors 7864').digest(len(data)); data=bytes(a^b for a,b in zip(data,mask))
clean=random.Random(631271)
for i in range(576): pix[i]=(pix[i]&254)|clean.randrange(2)
positions=random.Random(77382191).sample(range(len(pix)),len(data)*8)
for i,pos in enumerate(positions): pix[pos]=(pix[pos]&254)|((data[i//8]>>(7-i%8))&1)
write(sys.argv[3],w,h,pix,filters,chunks)
