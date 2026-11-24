import sys,struct
from common import read,positions
w,h,rows,_,_=read(sys.argv[1]); ps=positions(w,h,32)
def get(pos):
 y,x=divmod(pos,w*3); return rows[y][x]&1
n=0
for p in ps: n=n*2+get(p)
assert n<=100000
ps=positions(w,h,(n+4)*8); data=bytearray()
for i in range(32,len(ps),8):
 v=0
 for p in ps[i:i+8]: v=v*2+get(p)
 data.append(v)
print(data.decode())
