# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
a=im.tobytes()
# sample() is not prefix stable across sizes, so derive full positions for each candidate length
for length in range(1,4096):
    ps=random.Random(19281371).sample(range(len(a)),(length+2)*8)
    head=bytes(sum((a[ps[j*8+i]]&1)<<(7-i) for i in range(8)) for j in range(2))
    mask=hashlib.shake_256(b'mountain-water-v1').digest(length+2)
    if int.from_bytes(bytes(x^y for x,y in zip(head,mask)), 'big')!=length:continue
    raw=bytes(sum((a[ps[j*8+i]]&1)<<(7-i) for i in range(8)) for j in range(length+2))
    try: print(bytes(x^y for x,y in zip(raw,mask))[2:].decode());break
    except UnicodeDecodeError:pass
else:raise ValueError('No message')
