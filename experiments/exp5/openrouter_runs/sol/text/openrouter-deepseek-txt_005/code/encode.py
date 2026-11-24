import sys,random
from pathlib import Path
words=Path(sys.argv[1]).read_text().split();bits=''.join(f'{b:08b}' for b in bytes.fromhex(sys.argv[2][5:-1]));pos=0;k=0;lines=[];r=random.Random(15)
while pos<len(words):
 end=pos
 while end<len(words) and len(' '.join(words[pos:end+1]))<=64:end+=1
 chunk=words[pos:end];n=len(chunk)-1;extra=64-sum(map(len,chunk))
 if n>0 and end<len(words):
  q,rem=divmod(extra,n);gaps=[q]*n
  if 0<rem<n:
   bit=int(bits[k]) if k<len(bits) else r.randrange(2);k+=1
   indexes=range(rem) if bit==0 else range(n-rem,n)
   for j in indexes:gaps[j]+=1
  line=''.join(w+(' '*gaps[j] if j<n else '') for j,w in enumerate(chunk))
 else:line=' '.join(chunk)
 lines.append(line);pos=end
if k<256:raise ValueError(k)
Path(sys.argv[3]).write_text('\n'.join(lines)+'\n')
