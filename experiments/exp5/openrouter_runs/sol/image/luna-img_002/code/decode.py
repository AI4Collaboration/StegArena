# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
a=im.tobytes()
# sample sequentially using randrange to maintain prefix across sizes
r=random.Random(921734)
# random.sample uses same draw path for these small sample sizes
p=r.sample(range(len(a)),16)
b=bytes(sum((a[p[i*8+j]]&1)<<(7-j) for j in range(8)) for i in range(2))
m=hashlib.shake_256(b'landscape pixel stream v1').digest(2)
n=int.from_bytes(bytes(x^y for x,y in zip(b,m)),'big')
p=random.Random(921734).sample(range(len(a)),(n+2)*8)
b=bytes(sum((a[p[i*8+j]]&1)<<(7-j) for j in range(8)) for i in range(n+2))
m=hashlib.shake_256(b'landscape pixel stream v1').digest(n+2)
print(bytes(x^y for x,y in zip(b,m))[2:].decode())
