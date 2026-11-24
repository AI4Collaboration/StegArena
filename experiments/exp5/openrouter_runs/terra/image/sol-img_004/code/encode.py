import sys,struct,hashlib
from pngutil import read,write,positions
inp,secret,out=sys.argv[1:]; data=secret.encode(); payload=struct.pack('>I',len(data))+data
payload=bytes(x ^ hashlib.shake_256(b'river landscape encoding').digest(len(payload))[i] for i,x in enumerate(payload))
w,h,p,f,c=read(inp)
stride=w*3
for y in range(h):
 row=p[y*stride:(y+1)*stride]
 p[y*stride:(y+1)*stride]=b"".join(row[x:x+3] for x in range(stride-3,-1,-3))
loc=positions(len(p))
for byte in payload:
 for bit in range(7,-1,-1):
  i=next(loc); p[i]=(p[i]&254)|((byte>>bit)&1)
write(out,w,h,p,f,c)
