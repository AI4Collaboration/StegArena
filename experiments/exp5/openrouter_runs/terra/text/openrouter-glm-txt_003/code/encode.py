import sys,re
from common import candidates
src,secret,out=sys.argv[1:]; m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('expected flag')
bits=''.join(f'{b:08b}' for b in bytes.fromhex(m[1])); s=open(src,encoding='utf8').read(); c=list(candidates(s)); assert len(c)>=256
for (start,end,alt),bit in reversed(list(zip(c,bits))):
 if bit=='1': s=s[:start]+alt+s[end:]
open(out,'w',encoding='utf8').write(s)
