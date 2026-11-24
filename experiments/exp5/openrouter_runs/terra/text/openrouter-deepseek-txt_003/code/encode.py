import sys,math,random
from pathlib import Path
from common import *
s=Path(sys.argv[1]).read_text(); s=pat.sub(lambda m:base.get(m.group(),m.group()),s); ms=matches(s); n=len(ms); k=next((j for j in range(1,n//2+1) if math.comb(n,j)>2**256),None); assert k
v=int(sys.argv[2][5:-1],16); total=math.comb(n,k); r=v+random.Random(17).randrange((total-1-v)//2**256+1)*2**256
out=[];last=0; remain=k
for i,m in enumerate(ms):
 c=math.comb(n-i-1,remain) if n-i-1>=remain else 0
 selected=remain>0 and r>=c
 if selected: r-=c;remain-=1
 out.extend((s[last:m.start()],alt[m.group()] if selected else m.group()));last=m.end()
out.append(s[last:]);Path(sys.argv[3]).write_text(''.join(out))
