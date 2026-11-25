import sys,struct
b=open(sys.argv[1],'rb').read(); p=8
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; v=b[p+8:p+8+n]; p+=n+12
 if t==b'PLTE': pal=v
bits=[pal[i*3+2]&1 for i in range(len(pal)//3)]
def take(n):
 global bits
 out=bytes(sum(bits[k*8+j]<<(7-j) for j in range(8)) for k in range(n)); bits=bits[n*8:]; return out
assert take(4)==b'PAL1'; print(take(70).decode())
