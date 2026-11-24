import sys,re,random
s=open(sys.argv[1],encoding='utf8').read(); secret=sys.argv[2]; raw=bytes.fromhex(secret[5:-1]); bits=''.join(f'{b:08b}' for b in raw); pos=0; out=[]; rng=random.Random(7331)
for p in s.split('\n\n'):
 if '\n' in p: out.append(p); continue
 lines=[]
 while len(p)>79:
  c=[m.start() for m in re.finditer(' ',p[:79])]
  if len(c)<4: break
  k=int(bits[pos:pos+2],2) if pos<len(bits) else rng.randrange(4)
  if pos<len(bits): pos+=2
  cut=c[-4+k]; lines.append(p[:cut]); p=p[cut+1:]
 lines.append(p); out.append('\n'.join(lines))
if pos<len(bits): raise ValueError('input too short')
open(sys.argv[3],'w',encoding='utf8').write('\n\n'.join(out))
