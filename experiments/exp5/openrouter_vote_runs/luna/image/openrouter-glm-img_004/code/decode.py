import sys,struct
b=open(sys.argv[1],'rb').read(); pos=8
while pos+12<=len(b):
 n=struct.unpack('>I',b[pos:pos+4])[0]; t=b[pos+4:pos+8]; d=b[pos+8:pos+8+n]; pos+=12+n
 if t==b'npTc': print(d[2:].decode(),end=''); break
