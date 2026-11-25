import sys,hashlib
from PIL import Image
K=b'dune-palette-2025'
def stream(s,n):return hashlib.shake_256(s).digest(n)
def main():
 a=Image.open(sys.argv[1]).convert('RGB').tobytes();used=set();pos=[];state=0
 while len(pos)<6336:
  c=stream(K+b'p'+state.to_bytes(4,'big'),65536);state+=1
  for j in range(0,len(c)-3,4):
   x=int.from_bytes(c[j:j+4],'big')%len(a)
   if x not in used:used.add(x);pos.append(x)
   if len(pos)==6336:break
 def raw(n):return [int(sum(a[pos[i+k*n]]&1 for k in range(11))>5) for i in range(n)]
 m=stream(K,72)
 def uw(b):return [x^((m[i//8]>>(7-i%8))&1) for i,x in enumerate(b)]
 h=uw(raw(16));n=int(''.join(map(str,h)),2);b=uw(raw((n+2)*8));d=bytes(int(''.join(map(str,b[i:i+8])),2) for i in range(0,len(b),8));print(d[2:].decode())
if __name__=='__main__':main()
