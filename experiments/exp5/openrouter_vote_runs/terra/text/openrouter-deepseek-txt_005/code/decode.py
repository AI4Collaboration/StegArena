import sys,zlib
from pathlib import Path
vals=[]; data=bytearray(); size=None
for para in Path(sys.argv[1]).read_text().split('\n\n')[1:]:
 lines=para.split('\n'); words=para.split()
 for line in lines[:-1]:
  lens=[]; length=0
  for j,w in enumerate(words):
   length+=len(w)+(j>0)
   if 40<=length<=100 and j+1<len(words): lens.append((abs(length-70),j+1))
   if length>100: break
  picks=sorted(n for _,n in sorted(lens)[:4]); n=len(line.split())
  if n not in picks: break
  vals.append(picks.index(n)); words=words[n:]
  if len(vals)==4:
   data.append(sum(v<<(6-2*i) for i,v in enumerate(vals))); vals=[]
   if len(data)==2: size=int.from_bytes(data,'big')
   if size is not None and len(data)==size+2:
    p=data[2:]
    if p[0]==72:
     a,b=p[1:3]; print(p[3:3+a].decode()+p[3+a+b:].hex()+p[3+a:3+a+b].decode())
    else: print(zlib.decompress(p[1:]).decode())
    sys.exit()
raise ValueError('incomplete')
