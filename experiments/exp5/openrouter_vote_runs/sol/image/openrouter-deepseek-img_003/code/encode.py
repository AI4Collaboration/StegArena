import sys,random,hashlib
from pngutil import load,save
src,secret,dst=sys.argv[1:]
header,pixels=load(src)
data=secret.encode(); data=len(data).to_bytes(2,'big')+data
mask=hashlib.shake_256(b'alpine-light-v1').digest(len(data)); data=bytes(a^b for a,b in zip(data,mask))
positions=random.Random(84620571).sample(range(len(pixels)),len(data)*8)
for i,p in enumerate(positions): pixels[p]=(pixels[p]&254)|((data[i//8]>>(7-i%8))&1)
save(dst,header,pixels)
