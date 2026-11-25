# /// script
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');px=im.load();rng=random.Random(917263);ps=rng.sample(range(im.width*im.height),560);data=bytes(sum((px[p%im.width,p//im.width][2]&1)<<(7-i) for i,p in enumerate(ps[k*8:(k+1)*8])) for k in range(70));stream=b''.join(hashlib.sha256(b'c9f2'+i.to_bytes(4,'big')).digest() for i in range(3));sys.stdout.write(bytes(a^b for a,b in zip(data,stream)).decode())
