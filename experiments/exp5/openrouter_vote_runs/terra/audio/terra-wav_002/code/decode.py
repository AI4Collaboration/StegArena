import sys,struct,array

def load(path):
 b=open(path,'rb').read(); p=12
 while p+8<=len(b):
  tag=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
  if tag==b'data':
   a=array.array('h'); a.frombytes(b[p+8:p+8+n]); return a
  p+=8+n+(n&1)
 raise ValueError('no data')
a=load('/workspace/input/input.wav'); b=load(sys.argv[1]); block=16000; pos=0
def byte():
 global pos
 val=0
 for _ in range(8):
  i=pos*block; x=a[i:i+block]; y=b[i:i+block]
  num=sum(u*v for u,v in zip(x,y)); den=sum(u*u for u in x)
  val=(val<<1)|(num>0.95*den); pos+=1
 return val
n=(byte()<<8)|byte()
if n>(len(a)//block//8-2): raise ValueError('invalid length')
print(bytes(byte() for _ in range(n)).decode())
