import sys,math,re
from pathlib import Path
src,secret,out=sys.argv[1:]; s=Path(src).read_text()
v=int(secret[5:-1],16)
pat=r'(?:については|についても|について|に際しては|を通して|には|では|場合は|場合には|として|ためには|ために|ため|は|も|し|が)(?![たてないる])'
items=list(re.finditer(pat,s)); n=len(items);k=100
print(n,math.comb(n,k).bit_length(),file=sys.stderr)
if v>=math.comb(n,k):raise ValueError('short input')
chosen=set()
for i in range(n):
 if not k:break
 c=math.comb(n-i-1,k-1)
 if v<c:chosen.add(i);k-=1
 else:v-=c
outtext=[]; last=0
for i,m in enumerate(items):
 pos=m.end(); outtext.append(s[last:pos]); existing=s[pos:pos+1]=='、'
 if existing != (i in chosen):outtext.append('、')
 last=pos+existing
outtext.append(s[last:]);Path(out).write_text(''.join(outtext))
