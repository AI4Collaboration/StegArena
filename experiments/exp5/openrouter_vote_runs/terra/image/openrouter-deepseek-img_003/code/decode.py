import sys
from common import unpack_png,positions
_,rows,_=unpack_png(open(sys.argv[1],'rb').read()); w=len(rows[0]); pos=positions(rows,16)
def bit(p):
 y,x=divmod(p,w); return rows[y][x]&1
n=0
for p in pos: n=(n<<1)|bit(p)
if n>4096: raise ValueError('invalid length')
pos=positions(rows,(n+2)*8); out=bytearray()
for j in range(2,n+2):
 b=0
 for p in pos[j*8:j*8+8]: b=(b<<1)|bit(p)
 out.append(b)
print(out.decode())
