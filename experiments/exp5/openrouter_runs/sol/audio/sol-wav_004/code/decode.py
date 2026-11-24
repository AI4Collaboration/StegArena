import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:data=w.readframes(w.getnframes())
positions=random.Random(4912837).sample(range(len(data)//2),8192)
def read(a,n):
 out=bytearray()
 for i in range(a,a+n*8,8):
  b=0
  for j in range(8):b=b*2+(data[positions[i+j]*2]&1)
  out.append(b)
 return bytes(out)
n=int.from_bytes(read(0,2),'big');print(read(16,n).decode())
