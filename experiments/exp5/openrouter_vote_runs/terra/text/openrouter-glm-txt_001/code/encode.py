import sys,re,math
src,secret,out=sys.argv[1:]
if not re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret):raise ValueError('expected flag')
s=open(src,encoding='utf-8').read().split('-----BEGIN PGP SIGNATURE-----')[0].rstrip(); matches=list(re.finditer(r'(?<=[a-z]) (?=[a-z])',s));n=len(matches);k=45;x=int(secret[5:-1],16)
if x>=math.comb(n,k):raise ValueError('too short')
chosen=[]
for i in range(k,0,-1):
 lo=i-1;hi=n-1
 while lo<hi:
  mid=(lo+hi+1)//2
  if math.comb(mid,i)<=x:lo=mid
  else:hi=mid-1
 chosen.append(lo);x-=math.comb(lo,i);n=lo
for idx in sorted(chosen,reverse=True):
 p=matches[idx].start();s=s[:p]+' '+s[p:]
open(out,'w',encoding='utf-8').write(s+'\n')
