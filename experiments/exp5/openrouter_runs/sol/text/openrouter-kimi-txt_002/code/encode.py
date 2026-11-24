import sys,re,secrets
src,secret,out=sys.argv[1:]
s=re.sub(r'\s*flag\{[^}]*\}\s*','\n',open(src).read()).strip()
bits=''.join(f'{b:08b}' for b in bytes.fromhex(secret[5:-1]));i=0;paras=[]
for p in s.split('\n\n'):
 w=p.split();lines=[]
 while w:
  if len(' '.join(w))<=80:
   lines.append(' '.join(w));break
  bit=int(bits[i]) if i<len(bits) else secrets.randbelow(2)
  opts=[n for n in range(1,len(w)) if 65<=len(' '.join(w[:n]))<=80 and n%2==bit]
  n=secrets.choice(opts) if opts else next(n for n in range(1,len(w)) if len(' '.join(w[:n]))>=40 and n%2==bit);i+=1
  lines.append(' '.join(w[:n]));w=w[n:]
 paras.append('\n'.join(lines))
assert i>=256
open(out,'w').write('\n\n'.join(paras)+'\n')
