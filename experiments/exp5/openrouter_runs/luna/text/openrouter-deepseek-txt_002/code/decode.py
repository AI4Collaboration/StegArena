import sys,hashlib,re
s=open(sys.argv[1],encoding='utf8').read(); runs=re.findall(r' +',s); words=re.split(r' +',s); orig=' '.join(words)
n=len(runs); seed=hashlib.sha256(orig.encode()).digest(); order=sorted(range(n),key=lambda i:hashlib.sha256(seed+i.to_bytes(4,'big')).digest())
vals=['1' if len(r)==2 else '0' for r in runs]; bits=''.join(vals[i] for i in order)
size=int(bits[:16],2); raw=bytes(int(bits[j:j+8],2) for j in range(16,16+size*8,8)); print(raw.decode())
