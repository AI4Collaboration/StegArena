import sys,re
inp,secret,out=sys.argv[1:]
s=open(inp).read().split('-----BEGIN PGP SIGNATURE-----')[0].rstrip()
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
data=bytes.fromhex(m.group(1)) if m else secret.encode()
bits=''.join(f'{x:08b}' for x in data); bits += '0'*(-len(bits)%2); i=0
outparas=[]
for p in s.rstrip().split('\n\n'):
 if '\n' in p or len(p)<100: outparas.append(p);continue
 words=p.split();lines=[]
 while len(' '.join(words))>90:
  candidates=[]; length=0
  for k,w in enumerate(words):
   length+=len(w)+(k>0)
   if length>=100: break
   if length>=55 and k+1<len(words): candidates.append((k+1,length))
  residues={x[1]%8 for x in candidates}
  width=3 if len(residues)==8 else (2 if len({x%4 for x in residues})==4 else (1 if len({x%2 for x in residues})==2 else 0))
  take=min(width,len(bits)-i)
  target=int(bits[i:i+take],2) if take else 0
  eligible=[x for x in candidates if x[1]%(2**take)==target]
  n,l=min(eligible,key=lambda x:abs(x[1]-76)); i+=take
  lines.append(' '.join(words[:n]));words=words[n:]
 lines.append(' '.join(words));outparas.append('\n'.join(lines))
if i<len(bits): raise ValueError('input too short')
open(out,'w').write('\n\n'.join(outparas)+'\n')
