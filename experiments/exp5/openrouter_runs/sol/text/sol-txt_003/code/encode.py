import sys,re,math
src,secret,dst=sys.argv[1:]
p=re.sub(r'\nReference identifier.*','',open(src).read(),flags=re.S).rstrip().split('\n\n')
n=int(secret[5:-1],16)
def perm(a):
 global n
 a=sorted(a);r=[];n,v=divmod(n,math.factorial(len(a)))
 for k in range(len(a),0,-1):
  q,v=divmod(v,math.factorial(k-1));r.append(a.pop(q))
 return r
body=[]
for t in p[4:-2]:body.append(''.join(perm(re.findall(r'[^。]+。|[^。]+$',t))))
body=perm(body);assert n==0
open(dst,'w').write('\n\n'.join(p[:4]+body+p[-2:])+'\n')
