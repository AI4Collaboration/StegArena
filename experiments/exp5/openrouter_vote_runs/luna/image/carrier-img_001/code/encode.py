import sys,random
from PIL import Image
src,secret,dst=sys.argv[1:4]; im=Image.open(src).convert('RGB'); pixels=list(im.getdata()); raw=secret.encode(); bits=[(b>>i)&1 for b in len(raw).to_bytes(4,'big')+raw for i in range(7,-1,-1)]
# encode in blue-channel LSB, pseudorandom pixels
idx=list(range(len(pixels))); random.Random(0x53414b555241).shuffle(idx)
for p,b in zip(idx,bits):
 v=list(pixels[p]);v[2]=(v[2]&254)|b;pixels[p]=tuple(v)
im.putdata(pixels); im.save(dst,'PNG',optimize=True)
