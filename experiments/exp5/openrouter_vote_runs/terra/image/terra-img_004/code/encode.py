import sys,zlib
from pngutil import read,write
inp,secret,out=sys.argv[1:]; w,h,rows,filters,chunks=read(inp)
p=zlib.compress(secret.encode(),9); assert len(p)<256
p=bytes([len(p)])+p
bits=[(v>>i)&1 for v in p for i in range(7,-1,-1)]; assert len(bits)<=h
for y,b in enumerate(bits):filters[y]=1 if b else 4
write(out,w,h,rows,filters,chunks)
