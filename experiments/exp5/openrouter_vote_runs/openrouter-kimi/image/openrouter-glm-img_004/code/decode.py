import sys,struct
b=open(sys.argv[1],'rb').read(); p=8; sizes=[]
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; p+=n+12
 if t==b'IDAT' and n in (65536,65537): sizes.append(n)
bits=''.join(str(n-65536) for n in sizes); n=int(bits[:32],2); bits=bits[32:32+8*n]
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
