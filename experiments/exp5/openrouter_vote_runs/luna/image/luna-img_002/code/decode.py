import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); pix=list(im.getdata()); n=len(pix)
indices=list(range(n)); random.Random(729184).shuffle(indices)
def readbits(start,count):
 out=[]
 for i in indices[start:start+count]: out.append((pix[i][2]&1))
 return out
def val(bits):
 x=0
 for b in bits:x=(x<<1)|b
 return x
length=val(readbits(0,32)); data=bytes(val(readbits(32+i*8,8)) for i in range(length)); print(data.decode(),end='')
