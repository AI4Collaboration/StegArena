from PIL import Image
import sys, random
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; p=im.load()
rng=random.Random(718239)
# known full payload size is read as prefix, hence infer total by first 2 bytes
it=iter(rng.sample(range(w*h),65535))
def getbyte():
 v=0
 for _ in range(8):
  i=next(it);v=(v<<1)|(p[i%w,i//w][2]&1)
 return v
n=(getbyte()<<8)|getbyte()
print(bytes(getbyte() for _ in range(n)).decode(),end='')
