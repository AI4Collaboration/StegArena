import sys
from common import read,indexes
w,h,rows,_,_=read(sys.argv[1]); bits=[]
for k in indexes(w,h):
 y,x=divmod(k,w*3); bits.append(rows[y][x]&1)
data=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8)); n=int.from_bytes(data[:2],'big'); print(data[2:2+n].decode())
