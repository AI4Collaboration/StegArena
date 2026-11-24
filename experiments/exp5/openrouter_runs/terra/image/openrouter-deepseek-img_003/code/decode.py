import sys
from codec import read,indices
chunks,rows,filters=read(sys.argv[1]); width=len(rows[0]); ix=indices(rows,16); n=0
for i in ix: y,x=divmod(i,width); n=(n<<1)|(rows[y][x]&1)
ix=indices(rows,(n+2)*8); data=bytearray()
for j in range(16,len(ix),8):
 b=0
 for i in ix[j:j+8]: y,x=divmod(i,width); b=(b<<1)|(rows[y][x]&1)
 data.append(b)
print(data.decode())
