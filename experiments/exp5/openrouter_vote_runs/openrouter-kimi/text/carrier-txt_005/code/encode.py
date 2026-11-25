import sys,re
from pairs import PAIRS
src,secret,out=sys.argv[1:]
assert secret.startswith('flag{') and secret.endswith('}')
bits=''.join(f'{int(c,16):04b}' for c in secret[5:-1])
text=open(src,encoding='utf-8').read()
# Build disjoint four-way synonym groups: two bits per surface token.
groups=[]; used=set()
i=0
while i+1<len(PAIRS) and len(groups)<128:
 a,b=PAIRS[i]; c,d=PAIRS[i+1]; i+=2
 toks=(a,b,c,d)
 if len(set(toks))==4 and not used.intersection(toks):
  groups.append(toks); used.update(toks)
if len(groups)<128: raise SystemExit(f'only {len(groups)} groups')
lookup={w:(g,j) for g,grp in enumerate(groups) for j,w in enumerate(grp)}
pattern=re.compile(r'(?<![А-Яа-яЁё])('+'|'.join(map(re.escape,sorted(used,key=len,reverse=True)))+r')(?![А-Яа-яЁё])')
pos=0
def sub(m):
 global pos
 if pos>=len(bits): return m.group()
 w=m.group(); g,j=lookup[w]; val=int(bits[pos:pos+2],2); pos+=2
 r=groups[g][val]
 if w[0].isupper(): r=r[0].upper()+r[1:]
 return r
text=pattern.sub(sub,text)
if pos!=len(bits): raise SystemExit(f'only {pos}/{len(bits)} bits')
open(out,'w',encoding='utf-8').write(text)
