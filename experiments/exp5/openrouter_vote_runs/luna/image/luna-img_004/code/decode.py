import sys
from PIL import Image
p=list(Image.open(sys.argv[1]).convert('RGB').getdata()); bits=[]
for px in p:
 bits.extend(c&1 for c in px)
def byte(i):
 v=0
 for b in bits[i:i+8]: v=(v<<1)|b
 return v
n=int.from_bytes(bytes(byte(i) for i in range(0,32,8)),'big')
print(bytes(byte(i) for i in range(32,32+8*n,8)).decode())
