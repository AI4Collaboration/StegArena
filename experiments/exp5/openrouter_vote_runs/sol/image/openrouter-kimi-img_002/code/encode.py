import sys,random
from PIL import Image
src,secret,dst=sys.argv[1:]
im=Image.open(src).convert('RGB');im.thumbnail((640,640))
d=bytearray(im.tobytes());msg=secret.encode();payload=len(msg).to_bytes(2,'big')+msg
for p,bit in zip(random.Random(719083).sample(range(len(d)),8192),[(v>>i)&1 for v in payload for i in range(7,-1,-1)]):d[p]=(d[p]&254)|bit
Image.frombytes('RGB',im.size,bytes(d)).save(dst)
