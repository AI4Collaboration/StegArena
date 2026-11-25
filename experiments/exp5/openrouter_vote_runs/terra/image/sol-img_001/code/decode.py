import sys,random,struct
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); b=im.tobytes(); rng=random.Random(92743957)
# sample prefix is independent of sample length only when selection algorithm is unchanged; use fixed-length shuffle instead
indices=list(range(len(b))); rng.shuffle(indices)

def extract(n):
 out=bytearray(n)
 for i,pos in enumerate(indices[:n*8]): out[i//8]|=(b[pos]&1)<<(7-i%8)
 return bytes(out)
n=struct.unpack('>I',extract(4))[0]
if n>100000: raise ValueError('invalid length')
sys.stdout.write(extract(n+4)[4:].decode())
