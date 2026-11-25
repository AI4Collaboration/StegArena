import sys,zlib,random
b=open(sys.argv[1],'rb').read();p=8;c=b'';w=int.from_bytes(b[16:20],'big')
while p<len(b):
 n=int.from_bytes(b[p:p+4],'big')
 if b[p+4:p+8]==b'IDAT':c+=b[p+8:p+8+n]
 p+=12+n
d=zlib.decompress(c);stride=w*3+1
pos=[p for p in random.Random(719083).sample(range(len(d)),8192) if p%stride!=0]
def byte(i):
 v=0
 for p in pos[i*8:i*8+8]:v=v*2+(d[p]&1)
 return v
n=byte(0)*256+byte(1)
print(bytes(byte(i) for i in range(2,n+2)).decode())
