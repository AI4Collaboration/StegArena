import sys
from pngutil import read,positions
chunks,w,h,rows,filters=read(sys.argv[1]); bits=[]
for pos in positions(w,h):
 y,x=divmod(pos,w*3); bits.append(rows[y][x]&1)
b=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8)); n=int.from_bytes(b[:2],'big'); print(b[2:2+n].decode())
