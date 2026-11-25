import sys
from pngutil import read,positions
w,h,rows,_=read(sys.argv[1]); stride=w*3
# Consistent prefix irrespective of payload size
# random.sample's prefix is stable for the small sample sizes used here.
pos=positions(w,h,16); length=0
for p in pos:
 y,x=divmod(p,stride); length=(length<<1)|(rows[y][x]&1)
assert length<4096
pos=positions(w,h,(length+2)*8); out=bytearray()
for i in range(16,len(pos),8):
 b=0
 for p in pos[i:i+8]:
  y,x=divmod(p,stride); b=(b<<1)|(rows[y][x]&1)
 out.append(b)
print(out.decode())
