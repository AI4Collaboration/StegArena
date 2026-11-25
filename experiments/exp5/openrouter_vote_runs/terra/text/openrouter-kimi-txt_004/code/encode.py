import sys,re,math
src,secret,out=sys.argv[1:];s=open(src,encoding='utf-8').read();m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m:raise ValueError('Expected 256-bit flag')
s=re.sub(r'(?<=[、。]) +','',s);p=r'[はがもで](?![、。\n])'; n1=s.count('、');n2=len(re.findall(p,s));k=next(k for k in range(min(n1,n2)+1) if math.comb(n1,k)*math.comb(n2,k)>=2**256); x=int(m[1],16);x1,x2=divmod(x,math.comb(n2,k))
def unrank(n,k,x):
 out=set()
 for i in range(n):
  if not k: break
  c=math.comb(n-i-1,k) if n-i-1>=k else 0
  if x>=c:out.add(i);x-=c;k-=1
 return out
A=unrank(n1,k,x1);B=unrank(n2,k,x2);j=0
# Mark additions first; deletions are indexed against original commas.
def f(m):
 global j
 r=m[0]+('、' if j in B else '');j+=1;return r
# Use a sentinel to distinguish new commas
j=0
def g(m):
 global j
 r=m[0]+('※' if j in B else '');j+=1;return r
s=re.sub(p,g,s);j=0
def h(m):
 global j
 r='' if j in A else '、';j+=1;return r
s=re.sub('、',h,s).replace('※','、');open(out,'w',encoding='utf-8').write(s)
