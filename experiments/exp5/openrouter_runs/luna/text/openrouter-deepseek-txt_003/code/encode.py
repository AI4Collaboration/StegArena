import sys
from pathlib import Path
src,secret,dst=sys.argv[1:]; t=Path(src).read_text(); bits=''.join(f'{b:08b}' for b in secret.encode()); chars=list(t); out=[]
for i,ch in enumerate(chars):
 out.append(ch)
 if i<len(bits): out.append('\u2060' if bits[i]=='0' else '\u2063')
Path(dst).write_text(''.join(out))
