import sys,re
from pathlib import Path
text=re.sub(r'\n*Reference identifier: flag\{[^}]+\}\s*$', '',Path(sys.argv[1]).read_text())
bits=''.join(f'{x:08b}' for x in bytes.fromhex(sys.argv[2][5:-1]));k=0;out=[]
for para in text.split('\n\n'):
 words=para.split();lines=[]
 while words:
  if len(words)<=12:
   lines.append(' '.join(words));break
  choices=[]
  for n0 in range(1,min(len(words),20)):
   width=len(' '.join(words[:n0]))
   choices.append((abs(width-76),n0))
  choices=sorted(choices)[:4]
  choices=sorted(n for _,n in choices)
  n=choices[int(bits[k:k+2],2) if k<len(bits) else 0]
  if k<len(bits):k+=2
  lines.append(' '.join(words[:n]));words=words[n:]
 out.append('\n'.join(lines))
assert k==len(bits)
Path(sys.argv[3]).write_text('\n\n'.join(out)+'\n')
