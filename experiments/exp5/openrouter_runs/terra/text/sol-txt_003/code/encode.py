import sys,re
from common import lookup,pattern
src,secret,out=sys.argv[1:];s=open(src,encoding='utf8').read();s=re.sub(r'\nReference identifier \(Base64\):[^\n]*\n?', '\n',s)
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m:raise ValueError('invalid secret')
bits=''.join(f'{x:08b}' for x in bytes.fromhex(m.group(1)))
ms=list(pattern.finditer(s))[:256]
if len(ms)<256:raise ValueError('insufficient capacity')
a=list(s)
for m,b in zip(ms,bits):
 if b=='1':a[m.start():m.end()]=lookup[m.group()]
open(out,'w',encoding='utf8').write(''.join(a))
