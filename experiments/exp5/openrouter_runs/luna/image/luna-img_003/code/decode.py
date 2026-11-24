import sys, random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); count=im.width*im.height*3
r=random.Random(0x71a94f)
def readbits(n):
    ix=r.sample(range(count),n); pix=im.load(); bits=[]
    for idx in ix:
        p=idx//3;c=idx%3;x=p%im.width;y=p//im.width
        bits.append(pix[x,y][c]&1)
    return bits
def by(bits):
    return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
header=by(readbits(16)); n=int.from_bytes(header,'big')
r=random.Random(0x71a94f); ix=r.sample(range(count),16+8*n)[16:]
pix=im.load(); bits=[]
for idx in ix:
 p=idx//3;c=idx%3;x=p%im.width;y=p//im.width;bits.append(pix[x,y][c]&1)
s=by(bits).decode(); print(s)
