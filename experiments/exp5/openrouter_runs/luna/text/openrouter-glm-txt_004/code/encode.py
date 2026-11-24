import sys
from pathlib import Path
src,secret,out=sys.argv[1:]
t=Path(src).read_text(); bits=''.join(f'{b:08b}' for b in secret.encode())
# Encode in zero-width joiner/non-joiner markers between existing characters.
r=[]
for i,c in enumerate(t):
 r.append(c)
 if i<len(bits): r.append('\u200c' if bits[i]=='0' else '\u200d')
Path(out).write_text(''.join(r))
