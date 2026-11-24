import sys,zlib
s=open(sys.argv[1],encoding='utf-8').read();bits=''
for pi,p in enumerate(s.split('\n\n')):
 if pi<2 or p.startswith('С уважением,'):continue
 lines=p.split('\n'); w=' '.join(lines).split()
 for line in lines[:-1]:
  cand=sorted((abs(len(' '.join(w[:k]))-62),k) for k in range(1,len(w)) if 45<=len(' '.join(w[:k]))<=80)
  k=len(line.split())
  if len(cand)>=2: bits+=str([cand[0][1],cand[1][1]].index(k))
  w=w[k:]
n=int(bits[:16],2); raw=bytes(int(bits[i:i+8],2) for i in range(16,16+n*8,8));print(('flag{'+raw[1:].hex()+'}') if raw[0]==1 else zlib.decompress(raw[1:]).decode())
