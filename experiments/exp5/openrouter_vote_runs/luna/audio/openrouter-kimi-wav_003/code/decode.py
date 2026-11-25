import sys,struct,random
x=bytearray(open(sys.argv[1],'rb').read()); pos=12
while 1:
 n=struct.unpack_from('<I',x,pos+4)[0]
 if x[pos:pos+4]==b'data': start=pos+8; size=n; break
 pos+=8+n+(n&1)
rng=random.Random(0x713c9a); inds=rng.sample(range(size//2), (2+100)*8*3)
def gb(j):
 b=0
 for k in range(8):
  ix=(j*8+k)*3
  bit=1 if sum(x[start+2*i]&1 for i in inds[ix:ix+3])>=2 else 0
  b=b*2+bit
 return b
length=gb(0)*256+gb(1)
print(bytes(gb(i) for i in range(2,length+2)).decode(),end='')
