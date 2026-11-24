import sys,hashlib
src,secret,out=sys.argv[1:]
data=open(src,encoding='utf8').read()
p=secret.encode(); bits=''.join(f'{x:08b}' for x in len(p).to_bytes(2,'big')+p)
# Scatter payload over all inter-word spaces using deterministic pseudorandom indices.
parts=data.split(' '); n=len(parts)-1
seed=hashlib.sha256(data.encode()).digest(); order=sorted(range(n),key=lambda i:hashlib.sha256(seed+i.to_bytes(4,'big')).digest())
if len(bits)>n: raise SystemExit('capacity')
vals=['0']*n
for i,b in zip(order,bits): vals[i]=b
outparts=[]
for i,x in enumerate(parts):
 outparts.append(x)
 if i<n: outparts.append('  ' if vals[i]=='1' else ' ')
open(out,'w',encoding='utf8').write(''.join(outparts))
