import sys,random,struct
from pngutil import load,save
src,secret,dst=sys.argv[1:]; ihdr,chunks,pixels,w,h,bpp=load(src); data=secret.encode(); payload=struct.pack('>I',len(data))+data
r=random.Random(664138); indexes=r.sample(range(len(pixels)//2,len(pixels)),len(payload)*8)
for j,i in enumerate(indexes): pixels[i]=(pixels[i]&254)|((payload[j//8]>>(7-j%8))&1)
save(dst,ihdr,chunks,pixels,w,h,bpp)
