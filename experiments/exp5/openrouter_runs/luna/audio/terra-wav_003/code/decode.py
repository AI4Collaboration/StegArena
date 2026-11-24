import sys,wave,array,math
with wave.open(sys.argv[1],'rb') as w:p=w.getparams();raw=w.readframes(p.nframes)
a=array.array('h');a.frombytes(raw)
if sys.byteorder!='little':a.byteswap()
n=len(a);stride=n-1
while math.gcd(stride,n)!=1:stride-=2
pos=1357919%n
def byte():
 global pos
 x=0
 for _ in range(8):
  vals=[]
  for j in range(5):vals.append(a[pos]&1);pos=(pos+stride)%n
  x=(x<<1)+(sum(vals)>=3)
 return x
length=byte()*256+byte()
print(bytes(byte() for _ in range(length)).decode())
