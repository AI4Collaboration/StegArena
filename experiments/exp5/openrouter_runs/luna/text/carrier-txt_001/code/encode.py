import sys,re
src,secret,dst=sys.argv[1:]; s=open(src,encoding='utf-8').read(); bits=''.join(f'{x:08b}' for x in secret.encode())
parts=re.split(r'(\s+)',s); ids=[i for i,p in enumerate(parts) if p and p.isspace() and '\n' not in p and '\r' not in p]
if len(ids)<len(bits): raise SystemExit('insufficient carrier')
sel=[ids[(k+1)*len(ids)//(len(bits)+1)] for k in range(len(bits))]
for i,b in zip(sel,bits): parts[i]='\u2009' if b=='1' else ' '
open(dst,'w',encoding='utf-8').write(''.join(parts))
