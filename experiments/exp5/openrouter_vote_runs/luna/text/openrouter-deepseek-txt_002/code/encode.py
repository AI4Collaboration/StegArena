import sys
s=open(sys.argv[1],encoding='utf8').read(); sec=sys.argv[2]; out=sys.argv[3]
bits=''.join(f'{b:08b}' for b in sec.encode()); parts=s.split(' ')
if len(parts)-1<len(bits): raise SystemExit('capacity')
r=[]
for i,p in enumerate(parts):
 r.append(p)
 if i<len(parts)-1:r.append(('\u00a0' if i<len(bits) and bits[i]=='1' else ' '))
open(out,'w',encoding='utf8').write(''.join(r))
