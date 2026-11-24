import sys,struct,random
from PIL import Image
src,secret,dest=sys.argv[1:]; im=Image.open(src).convert('RGB').quantize(colors=256,method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); im.info.clear()
p=bytearray(im.tobytes()); palette=im.getpalette(); data=secret.encode(); assert len(data)<=1020
payload=struct.pack('>H',len(data))+data
loc=random.Random(20260418).sample(range(len(p)),8192)
nearest=[]
for a in range(256):
 nearest.append(min((b for b in range(256) if (b&1)!=(a&1)),key=lambda b: sum((palette[3*a+j]-palette[3*b+j])**2 for j in range(3))))
for i,idx in enumerate(loc[:len(payload)*8]):
 bit=(payload[i//8]>>(7-i%8))&1
 if (p[idx]&1)!=bit: p[idx]=nearest[p[idx]]
im.frombytes(bytes(p)); im.save(dest,optimize=True)
