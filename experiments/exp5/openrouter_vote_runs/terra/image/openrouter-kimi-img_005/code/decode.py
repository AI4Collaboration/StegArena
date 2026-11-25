import sys
from pngutil import read,positions
w,h,p,c=read(sys.argv[1]); n=0
for i in positions(len(p),8): n=(n<<1)|(p[i]&1)
length=n&127; indices=positions(len(p),(length+1)*8); data=bytearray(length+1)
for i,idx in enumerate(indices): data[i//8]|=(p[idx]&1)<<(7-i%8)
print('flag{'+data[1:].hex()+'}' if n&128 else data[1:].decode())
