import sys
from PIL import Image
import numpy as np

pixels=np.array(Image.open(sys.argv[1]).convert('RGBA'))[:,:,3].reshape(-1)
def read(start,n):
 bits=''.join(str(int(x&1)) for x in pixels[start:start+n])
 return bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
length=int.from_bytes(read(0,32),'big')
print(read(32,length*8).decode())
