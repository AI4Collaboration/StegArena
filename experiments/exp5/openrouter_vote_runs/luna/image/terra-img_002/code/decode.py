# /// script
# dependencies = ["Pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');w,h=im.size;p=im.load();rng=random.Random(492817)
def read(n):
 inds=rng.sample(range(w*h),n);return ''.join(str(p[i%w,i//w][2]&1) for i in inds)
length=int(read(16),2);data=read(length*8);print(bytes(int(data[i:i+8],2) for i in range(0,len(data),8)).decode())
