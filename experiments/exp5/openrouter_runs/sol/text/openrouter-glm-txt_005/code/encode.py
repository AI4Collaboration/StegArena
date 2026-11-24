import sys,textwrap
from pathlib import Path
src,secret,out=sys.argv[1:]
data=secret.encode(); bits=''.join(f'{b:08b}' for b in bytes([len(data)])+data)
s=Path(src).read_text(); lines=[]
for p in s.split('\n\n'):
    lines.extend(textwrap.wrap(p,width=38,break_long_words=False,break_on_hyphens=False));lines.append('')
assert len(lines)>=len(bits)
Path(out).write_bytes(b''.join(line.encode()+ (b'\r\n' if i<len(bits) and bits[i]=='1' else b'\n') for i,line in enumerate(lines)))
