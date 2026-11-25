import sys,struct
b=open(sys.argv[1],'rb').read()
pos=12
while pos+8<=len(b):
 tag=b[pos:pos+4]; n=struct.unpack_from('<I',b,pos+4)[0]; d=b[pos+8:pos+8+n]
 if tag==b'LIST' and d[:4]==b'INFO':
  q=4
  while q+8<=len(d):
   t=d[q:q+4]; z=struct.unpack_from('<I',d,q+4)[0]; val=d[q+8:q+8+z]
   if t==b'INAM': print(val.rstrip(b'\0').decode()); sys.exit(0)
   q+=8+z+(z&1)
 pos+=8+n+(n&1)
