import sys,re,math
secret=sys.argv[2]; assert secret.startswith('flag{') and secret.endswith('}') and len(secret)==70
n=int(secret[5:-1],16);out=[]
for line in open(sys.argv[1],encoding='utf8').read().splitlines():
 p=' '.join(line.split())
 if not p:continue
 a=re.split(r'(?<=[.!?]) (?=[А-Я])',p); pool=sorted(a); f=math.factorial(len(pool));rank=n%f;n//=f;arr=[]
 for k in range(len(pool),0,-1):
  factor=math.factorial(k-1);i,rank=divmod(rank,factor);arr.append(pool.pop(i))
 out.append(' '.join(arr))
if n:raise ValueError('insufficient capacity')
open(sys.argv[3],'w',encoding='utf8').write('\n\n'.join(out)+'\n')
