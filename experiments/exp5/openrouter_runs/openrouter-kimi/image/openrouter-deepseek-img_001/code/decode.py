import sys,struct,hashlib
b=open(sys.argv[1],'rb').read(); p=8; out=None
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n]; p+=n+12
 if t==b'prVt': out=d
stream=hashlib.shake_256(b'png-ancillary-v4').digest(len(out))
print(bytes(a^b for a,b in zip(out,stream)).split(b'\0')[0].decode())
