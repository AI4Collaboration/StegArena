import sys,struct
D=open(sys.argv[1],'rb').read(); p=8; vals=[]
while p<len(D):
 n=struct.unpack('>I',D[p:p+4])[0]; t=D[p+4:p+8]
 if t==b'IDAT' and 4096<=n<=4351: vals.append(n-4096)
 p+=n+12
n=struct.unpack('>I',bytes(vals[:4]))[0]; sys.stdout.write(bytes(vals[4:4+n]).decode())
