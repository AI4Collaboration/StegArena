import sys,re,math
inp,secret,out=sys.argv[1:]
s=open(inp).read().split('-----BEGIN PGP SIGNATURE-----')[0].rstrip()+'\n'
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('Expected flag with 64 hex digits')
# Select a sparse subset of ordinary word spaces using combinatorial coding.
spaces=list(re.finditer(r'(?<=[a-z]) (?=[a-z])',s)); N=len(spaces);k=1
value=int(m.group(1),16)
while math.comb(N,k)<=2**256: k+=1
chosen=[];v=value; upper=N
for j in range(k,0,-1):
 lo=j-1;hi=upper-1
 while lo<hi:
  mid=(lo+hi+1)//2
  if math.comb(mid,j)<=v:lo=mid
  else:hi=mid-1
 chosen.append(lo);v-=math.comb(lo,j);upper=lo
idx={spaces[x].start() for x in chosen}
open(out,'w').write(''.join(('  ' if i in idx else c) for i,c in enumerate(s)))
