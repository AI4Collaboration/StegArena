import sys,math
from pathlib import Path
p=Path(sys.argv[1]).read_text().split('\n\n');v=int(sys.argv[2][5:-1],16)
# Encode the low-order bits through conventional punctuation choices.
s='\n\n'.join(p)
for _ in range(12):
 pos=s.find('、');s=s[:pos]+('，' if v&1 else '､')+s[pos+1:];v>>=1
s=s.replace('､','、');p=s.split('\n\n')
def perm(a):
 global v
 a=sorted(a);r=v%math.factorial(len(a));v//=math.factorial(len(a));o=[]
 while a:
  f=math.factorial(len(a)-1);i,r=divmod(r,f);o.append(a.pop(i))
 return o
b=[]
for x in p[2:-1]:
 a=[z+'。' for z in x.split('。') if z];b.append(''.join(perm(a)))
b=perm(b)
assert v==0
Path(sys.argv[3]).write_text('\n\n'.join(p[:2]+b+p[-1:]))
