import sys, random
from PIL import Image
raw=Image.open(sys.argv[1]).convert('RGB').tobytes(); r=random.Random(893741)
def read(indices,n):
 out=bytearray()
 for j in range(n):
  out.append(sum((raw[indices[j*8+i]]&1)<<i for i in range(8)))
 return bytes(out)
idx=r.sample(range(len(raw)),8*(5+1000)); hdr=read(idx,5); n=int.from_bytes(hdr[3:5],'big')
print(read(idx,5+n)[5:].decode(),end='')
