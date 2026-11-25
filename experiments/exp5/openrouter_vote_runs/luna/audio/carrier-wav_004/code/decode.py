import sys,struct,random
b=open(sys.argv[1],'rb').read();p=12
while p+8<=len(b):
 t=b[p:p+4];n=struct.unpack_from('<I',b,p+4)[0]
 if t==b'data':start=p+8;size=n;break
 p+=8+n+(n&1)
r=random.Random(73421); slots=list(range(size//2));r.shuffle(slots)
def val(offset,n):
 x=0
 for i in range(n):x=x*2+(b[start+2*slots[offset+i]]&1)
 return x
l=val(0,16);print(bytes(val(16+i*8,8) for i in range(l)).decode(),end='')
