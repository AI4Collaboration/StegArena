import sys,re
from pairs import PAIRS
text=open(sys.argv[1],encoding='utf-8').read()
groups=[];used=set();i=0
while i+1<len(PAIRS) and len(groups)<128:
 a,b=PAIRS[i];c,d=PAIRS[i+1];i+=2;toks=(a,b,c,d)
 if len(set(toks))==4 and not used.intersection(toks):groups.append(toks);used.update(toks)
lookup={w:(g,j) for g,grp in enumerate(groups) for j,w in enumerate(grp)}
pattern=re.compile(r'(?<![А-Яа-яЁё])('+'|'.join(map(re.escape,sorted(used,key=len,reverse=True)))+r')(?![А-Яа-яЁё])')
bits=''
for m in pattern.finditer(text):
 if len(bits)>=256:break
 bits+=f'{lookup[m.group().lower()][1]:02b}'
hexpart=''.join(f'{int(bits[i:i+4],2):x}' for i in range(0,256,4))
print('flag{'+hexpart+'}')
