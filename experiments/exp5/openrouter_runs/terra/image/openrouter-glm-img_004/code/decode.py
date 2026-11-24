import sys
from codec import read,indexes
_,_,_,pix,_=read(sys.argv[1]); idx=indexes(len(pix),16)
n=0
for i in idx: n=(n<<1)|(pix[i]&1)
idx=indexes(len(pix),(n+2)*8); data=bytearray()
for j in range(16,len(idx),8):
    b=0
    for i in idx[j:j+8]: b=(b<<1)|(pix[i]&1)
    data.append(b)
print(data.decode())
