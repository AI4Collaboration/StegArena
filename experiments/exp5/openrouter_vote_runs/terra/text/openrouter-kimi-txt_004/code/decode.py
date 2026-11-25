import sys,re,math
original=open('/workspace/input/input.txt',encoding='utf-8').read();original=re.sub(r'(?<=[、。]) +','',original);s=open(sys.argv[1],encoding='utf-8').read();p=r'[はがもで](?![、。\n])';positions={m.end() for m in re.finditer(p,original)};a=[];b=[];j=0
for i,c in enumerate(original,1):
 if c=='、':
  v=not (j<len(s) and s[j]=='、');a.append(v);j+=not v
 else:
  if j>=len(s) or s[j]!=c:raise ValueError('Invalid message')
  j+=1
 if i in positions:
  v=j<len(s) and s[j]=='、';b.append(v);j+=v
n1=len(a);n2=len(b);k=next(k for k in range(min(n1,n2)+1) if math.comb(n1,k)*math.comb(n2,k)>=2**256)
def rank(a,k):
 n=len(a);x=0
 for i,v in enumerate(a):
  if v:x+=math.comb(n-i-1,k) if n-i-1>=k else 0;k-=1
  if not k:break
 return x
x=rank(a,k)*math.comb(n2,k)+rank(b,k);print('flag{'+x.to_bytes(32,'big').hex()+'}')
