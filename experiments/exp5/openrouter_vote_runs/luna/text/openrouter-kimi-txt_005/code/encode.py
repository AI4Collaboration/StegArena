import sys
src, secret, dst=sys.argv[1:]
t=open(src,encoding='utf-8').read()
bits=''.join(f'{x:08b}' for x in secret.encode())+'00000000'
# encode bit in spacing after tokens: preserve ordinary spacing; use 2 spaces for one.
import re
matches=list(re.finditer(r'(?<=\S) ',t))
if len(matches)<len(bits): raise SystemExit('not enough positions')
out=[]; p=0
for i,m in enumerate(matches):
 out.append(t[p:m.start()+1]);
 if i<len(bits) and bits[i]=='1': out.append(' ')
 p=m.end()
out.append(t[p:])
open(dst,'w',encoding='utf-8').write(''.join(out))
