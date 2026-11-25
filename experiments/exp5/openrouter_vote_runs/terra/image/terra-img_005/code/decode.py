import sys,zlib
p=open(sys.argv[1],'rb').read();i=8;vals=[]
while i<len(p):
 n=int.from_bytes(p[i:i+4],'big');t=p[i+4:i+8];i+=n+12
 if t==b'IDAT':
  vals.append(n-8192)
  if len(vals)>1 and len(vals)==vals[0]+1:break
print(zlib.decompress(bytes(vals[1:])).decode())
