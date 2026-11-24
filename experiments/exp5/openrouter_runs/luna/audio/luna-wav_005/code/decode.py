import sys,random
D=open(sys.argv[1],'rb').read(); p=12
while 1:
 name=D[p:p+4]; n=int.from_bytes(D[p+4:p+8],'little'); s=p+8
 if name==b'data': break
 p=s+n+(n&1)
r=random.Random(739182); inds=r.sample(range(n//2),800)
def byte(k):
 v=0
 for i in inds[k*8:k*8+8]: v=(v<<1)|(D[s+2*i]&1)
 return v
length=int.from_bytes(bytes(byte(i) for i in range(4)),'big')
print(bytes(byte(i+4) for i in range(length)).decode(),end='')
