import sys,struct
from PIL import Image
p=Image.open(sys.argv[1]).convert('RGB').load(); w,h=Image.open(sys.argv[1]).size
bits=[]
for y in range(h):
 for x in range(w): bits.append(str(p[x,y][2]&1))
s=bytes(int(''.join(bits[i:i+8]),2) for i in range(0,8*10000,8))
if s[:4]!=b'SEC1': raise SystemExit('not found')
n=struct.unpack('>I',s[4:8])[0]; print(s[8:8+n].decode(),end='')
