import sys,re,math

def sentences(p): return re.split(r'(?<=[.!?])\s+',p)
def capacity(p): return min(7,len(sentences(p))) if len(p)>500 else 0
def permute(items,rank):
 out=[]; items=sorted(items)
 while items:
  f=math.factorial(len(items)-1);i,rank=divmod(rank,f);out.append(items.pop(i))
 return out
if __name__=='__main__':
 text=open(sys.argv[1]).read(); secret=sys.argv[2];n=int(secret[5:-1],16); out=[]
 for p in text.split('\n\n'):
  k=capacity(p)
  if k:
   ss=sentences(p); base=math.factorial(k); n,r=divmod(n,base);ss[-k:]=permute(ss[-k:],r);p=' '.join(ss)
  out.append(p)
 assert n==0,'insufficient capacity'
 open(sys.argv[3],'w').write('\n\n'.join(out))
