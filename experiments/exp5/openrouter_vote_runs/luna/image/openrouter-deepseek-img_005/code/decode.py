import sys,struct
b=open(sys.argv[1],'rb').read();p=8
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0];t=b[p+4:p+8];d=b[p+8:p+8+n]
 if t==b'npAg': print(d.decode());break
 p+=n+12
