import sys,zlib,struct
from encode import chunks,rows,positions
cs=list(chunks(open(sys.argv[1],'rb').read())); w,h,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',cs[0][1]); assert depth==8 and color==2 and interlace==0
rs,_=rows(zlib.decompress(b''.join(d for t,d in cs if t==b'IDAT')),w,h,3)
def get(n):
 bits=[]
 for p in positions(w,h,n*8):
  y,x=divmod(p,w*3); bits.append(rs[y][x]&1)
 return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
n=int.from_bytes(get(2),'big'); print(get(n+2)[2:].decode())
