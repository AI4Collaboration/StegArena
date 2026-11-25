import sys,random,struct,hashlib
from PIL import Image
src,msg,dst=sys.argv[1:]; im=Image.open(src).convert('RGB'); raw=msg.encode(); data=struct.pack('>I',len(raw))+raw
key=hashlib.sha256(b'landscape watercolor dithering 1947').digest()
data=bytes(x^key[i%len(key)] for i,x in enumerate(data))
bits=[(x>>i)&1 for x in data for i in range(7,-1,-1)]
flat=[v for px in im.getdata() for v in px]; n=len(flat); idx=list(range(n));random.Random(928374).shuffle(idx)
for i,b in zip(idx,bits): flat[i]=(flat[i]&254)|b
im.putdata([tuple(flat[i:i+3]) for i in range(0,n,3)]);im.save(dst,'PNG',optimize=True)
