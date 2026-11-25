import sys
from pathlib import Path
bits=''
for p in Path(sys.argv[1]).read_text().strip().split('\n\n'):
 lines=p.splitlines();words=p.split()
 for line in lines[:-1]:
  choices=[];length=0
  for i,w in enumerate(words):
   length+=len(w)+(i>0)
   if length>115:break
   if length>=40 and i<len(words)-1:choices.append((abs(length-78),i+1))
  choices=sorted(sorted(choices)[:8],key=lambda x:x[1]); n=len(line.split())
  bits+=f'{[x[1] for x in choices].index(n):03b}';words=words[n:]
if len(bits)<256:raise ValueError('insufficient data')
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
