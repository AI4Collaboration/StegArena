import sys,struct
b=open(sys.argv[1],'rb').read(); p=8
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n]
 if t==b'tEXt' and d.startswith(b'Comment\0'):
  print(d.split(b'\0',1)[1].decode()); break
 p+=12+n
