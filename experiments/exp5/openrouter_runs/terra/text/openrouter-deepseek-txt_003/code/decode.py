import sys,math
from pathlib import Path
from common import *
ms=matches(Path(sys.argv[1]).read_text()); n=len(ms); k=next(j for j in range(1,n//2+1) if math.comb(n,j)>2**256); remain=k;r=0
for i,m in enumerate(ms):
 if m.group() in base:
  r+=math.comb(n-i-1,remain) if n-i-1>=remain else 0;remain-=1
print('flag{'+format(r%(2**256),'064x')+'}')
