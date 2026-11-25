import sys, hashlib, random
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
w,h=im.size
raw=bytearray(im.tobytes())
seed=893741
r=random.Random(seed)
# frame allows validation
msg=secret.encode(); bits=[]
frame=b'SG1'+len(msg).to_bytes(2,'big')+msg
for b in frame:
    bits.extend((b>>i)&1 for i in range(8))
indices=random.Random(893741).sample(range(len(raw)),len(bits))
for idx,bit in zip(indices,bits): raw[idx]=(raw[idx]&0xfe)|bit
Image.frombytes('RGB',(w,h),bytes(raw)).save(dst,'PNG',optimize=True)
