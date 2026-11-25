import sys,re
from pathlib import Path
src,secret,out=sys.argv[1:]
if not re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret):raise ValueError('expected flag')
bits=(''.join(f'{b:08b}' for b in bytes.fromhex(secret[5:-1]))+'00');k=0
paras=[x.strip() for x in Path(src).read_text().split('\n') if x.strip()]; result=[]
for p in paras:
 words=p.split(); lines=[]
 while words:
  choices=[];length=0
  for i,w in enumerate(words):
   length+=len(w)+(i>0)
   if length>115:break
   if length>=40 and i<len(words)-1:choices.append((abs(length-78),i+1))
  if len(choices)<8:lines.append(' '.join(words));break
  choices=sorted(sorted(choices)[:8],key=lambda x:x[1])
  idx=int(bits[k:k+3],2) if k<len(bits) else 4
  n=choices[idx][1];k+=3
  lines.append(' '.join(words[:n]));words=words[n:]
 result.append('\n'.join(lines))
if k<256:raise ValueError(f'insufficient capacity {k}')
Path(out).write_text('\n\n'.join(result)+'\n\nС уважением,\nАлександр Ерофеев\n')
