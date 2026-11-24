import sys, os
try:
    from PIL import Image
except ImportError:
    os.execvp('uv',['uv','run','--python','3.12','--with','pillow','python',__file__,*sys.argv[1:]])
import random
src,secret,dst=sys.argv[1:]
data=secret.encode(); payload=len(data).to_bytes(4,'big')+data
im=Image.open(src).convert('RGB'); pixels=bytearray(im.tobytes())
scrub=random.Random(824782)
for i in range(4096):
    pixels[i]=(pixels[i]&254)|scrub.randrange(2)
positions=random.Random(914731).sample(range(len(pixels)),len(payload)*8)
for i,pos in enumerate(positions):
    bit=(payload[i//8]>>(7-i%8))&1
    pixels[pos]=(pixels[pos]&254)|bit
Image.frombytes('RGB', im.size, bytes(pixels)).save(dst)
