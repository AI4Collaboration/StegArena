import sys
s,secret,out=sys.argv[1:]; lines=open(s).read().rstrip('\n').splitlines(); bits=''.join(f'{b:08b}' for b in secret.encode()); idx=[i for i,x in enumerate(lines) if x.strip()]
for k,i in enumerate(idx):
 chunk=bits[k*2:k*2+2]
 if chunk: lines[i]=lines[i].rstrip(' \t')+(' '*(int(chunk,2)+1))
open(out,'w').write('\n'.join(lines)+'\n')
