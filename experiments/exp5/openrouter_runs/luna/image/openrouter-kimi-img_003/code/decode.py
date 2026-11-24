import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); pix=list(im.getdata()); n=len(pix)
r=random.Random(0x715ac); inds=list(range(n)); r.shuffle(inds)
def getbits(count):
 return [pix[inds[k]][2]&1 for k in range(count)]
def val(bits):
 x=0
 for b in bits:x=(x<<1)|b
 return x
ln=val(getbits(16)); bits=getbits((2+ln)*8)[16:]
print(bytes(val(bits[i:i+8]) for i in range(0,len(bits),8)).decode())
