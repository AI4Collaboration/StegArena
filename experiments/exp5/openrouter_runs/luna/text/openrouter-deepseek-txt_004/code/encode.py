import sys,re
from pathlib import Path
src,secret,out=sys.argv[1:]
t=Path(src).read_text(); raw=secret.encode(); bits=''.join(f'{x:08b}' for x in raw); bits += '0'*(-len(bits)%2)
vals=[bits[i:i+2] for i in range(0,len(bits),2)]
i=0; result=[]
for c in t:
 result.append(c)
 if c in '。、':
  if i<len(vals): result.append(' '*(int(vals[i],2)+1)); i+=1
  else: pass
if i<len(vals): raise SystemExit('insufficient capacity')
Path(out).write_text(''.join(result))
