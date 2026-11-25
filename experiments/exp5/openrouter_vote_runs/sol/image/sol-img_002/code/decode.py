import sys,random
from PIL import Image
a=Image.open(sys.argv[1]).convert('RGB').tobytes(); positions=random.Random(90219485).sample(range(len(a)),2048)
p=bytearray(256)
for j,k in enumerate(positions): p[j//8]|=(a[k]&1)<<(7-j%8)
print('flag{'+p[1:1+p[0]].hex()+'}')
