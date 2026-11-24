import sys,struct
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');p=im.load();w,h=im.size;N=w*h
for n in range(1,257):
 m=(4+n)*8; bits=[]
 for i in range(m):
  pos=i*N//m;bits.append((p[pos%w,pos//w][0]>>1)&1)
 raw=bytes(sum(bits[j+k]<<(7-k) for k in range(8)) for j in range(0,m,8))
 if struct.unpack('>I',raw[:4])[0]==n:
  print(raw[4:].decode());break
else: raise SystemExit('not decoded')
