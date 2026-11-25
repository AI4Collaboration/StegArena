import sys
from encode import read,positions
cs,w,h,fs,rows=read(sys.argv[1]); ps=positions(w,h,16); n=0
for pos in ps:
 y,x=divmod(pos,w*3); n=n*2+(rows[y][x]&1)
ps=positions(w,h,(n+2)*8); out=bytearray()
for i in range(n+2):
 v=0
 for pos in ps[i*8:i*8+8]:
  y,x=divmod(pos,w*3); v=v*2+(rows[y][x]&1)
 out.append(v)
print(out[2:].decode())
