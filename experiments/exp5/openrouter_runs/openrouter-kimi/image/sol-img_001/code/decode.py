import sys,struct
p=open(sys.argv[1],'rb').read(); pos=8; out=[]
while pos<len(p):
 n=struct.unpack('>I',p[pos:pos+4])[0]; typ=p[pos+4:pos+8]
 if typ==b'IDAT' and 1024<=n<=1279: out.append(n-1024)
 pos+=n+12
b=bytes(out); assert b[:4]==b'IDAT'; print(b[5:5+b[4]].decode())
