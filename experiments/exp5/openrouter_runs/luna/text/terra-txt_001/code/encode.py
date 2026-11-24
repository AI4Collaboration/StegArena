import sys
src,secret,out=sys.argv[1:]
t=open(src,encoding='utf8').read().lower(); b=''.join(f'{x:08b}' for x in secret.encode())+'00000000'; idx=[i for i,c in enumerate(t) if c.isalpha()]
for j,bit in enumerate(b):
 i=idx[(j*len(idx))//len(b)]; t=t[:i]+(t[i].upper() if bit=='1' else t[i].lower())+t[i+1:]
open(out,'w',encoding='utf8').write(t)
