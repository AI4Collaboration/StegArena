import sys,math
from common import base,candidates
s=base();cs=candidates(s);t=open(sys.argv[1],encoding='utf8').read();pos=0; j=0; selected=[]
for p,a,b in cs:
 chunk=s[pos:p]; assert t[j:j+len(chunk)]==chunk
 j+=len(chunk)
 if t.startswith(a,j): selected.append(False);j+=len(a)
 elif t.startswith(b,j): selected.append(True);j+=len(b)
 else: raise ValueError('mismatch')
 pos=p+len(a)
assert t[j:]==s[pos:]
n=len(cs);k=sum(selected);v=0
for i,flag in enumerate(selected):
 if flag:
  v+=math.comb(n-i-1,k) if n-i-1>=k else 0
  k-=1
print('flag{'+format(v,'064x')+'}')
