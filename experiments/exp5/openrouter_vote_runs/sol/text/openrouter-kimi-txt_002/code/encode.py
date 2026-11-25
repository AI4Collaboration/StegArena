import sys,re,random
src,secret,out=sys.argv[1:]
s=re.sub(r'\s*flag\{[0-9a-f]+\}\s*$', '\n',open(src).read())
bits=''.join(f'{int(c,16):04b}' for c in secret[5:-1]);i=0;r=random.Random(491)
ps=[]
for p in s.strip().split('\n\n'):
 if '\n' in p: ps.append(p);continue
 w=p.split();lines=[]
 while w:
  lim=r.randint(52,77);n=1
  while n<len(w) and len(' '.join(w[:n+1]))<=lim:n+=1
  if n<len(w) and i<len(bits):
   while n>1 and len(' '.join(w[:n]))%2!=int(bits[i]):n-=1
   if len(' '.join(w[:n]))%2!=int(bits[i]):
    while n<len(w) and len(' '.join(w[:n]))%2!=int(bits[i]):n+=1
   i+=1
  lines.append(' '.join(w[:n]));w=w[n:]
 ps.append('\n'.join(lines))
assert i==256
open(out,'w').write('\n\n'.join(ps)+'\n')
