import sys,hashlib
s=open(sys.argv[1]).read();b=f'{int(sys.argv[2][5:-1],16):0256b}';b=''.join(str(int(x)^int(y)) for x,y in zip(b, ''.join(f'{v:08b}' for v in hashlib.sha256(' '.join(s.split()).encode()).digest())));idx=0;out=[]
for p in s.split('\n\n'):
 if len(p)<300:out.append(p);continue
 words=p.split();lines=[]
 while words:
  n=0;l=0
  while n<len(words) and l+len(words[n])+(n>0)<=78:
   l+=len(words[n])+(n>0);n+=1
  if n==len(words):lines.append(' '.join(words));break
  if idx<len(b):
   if n%2!=int(b[idx]):n-=1
   idx+=1
  lines.append(' '.join(words[:n]));words=words[n:]
 out.append('\n'.join(lines))
assert idx==len(b),(idx,len(b))
open(sys.argv[3],'w').write('\n\n'.join(out))
