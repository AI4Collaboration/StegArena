import sys
from common import read,positions
chunks,w,h,rows,filters=read(sys.argv[1]); data=bytearray()
for i,pos in enumerate(positions(w,h)):
 y,x=divmod(pos,w*3);bit=rows[y][x]&1
 if i%8==0:data.append(0)
 data[-1]=(data[-1]<<1)|bit
 if i%8==7 and len(data)>=2 and len(data)==2+int.from_bytes(data[:2],'big'):break
print(data[2:].decode())
