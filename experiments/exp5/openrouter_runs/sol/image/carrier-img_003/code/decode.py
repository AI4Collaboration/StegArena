import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
# sample must be generated at the same final size; use fixed-size reserved stream
# Python's sample yields consistent prefixes for these small sample sizes.
def extract(n):
    indices=random.Random(761309).sample(range(len(data)),n*8)
    out=bytearray(n)
    for j,idx in enumerate(indices): out[j//8]|=(data[idx]&1)<<(7-j%8)
    return bytes(out)
length=int.from_bytes(extract(2),'big')
print(extract(length+2)[2:].decode())
