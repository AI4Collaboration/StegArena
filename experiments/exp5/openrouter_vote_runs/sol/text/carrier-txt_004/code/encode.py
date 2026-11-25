import sys
from pathlib import Path
src,secret,out=sys.argv[1:]
s=Path(src).read_text();bits=''.join(f'{b:08b}' for b in bytes.fromhex(secret[5:-1]));lines=[]
for p in s.split('\n'):
 while len(p)>18:
  lines.append(p[:18]);p=p[18:]
 lines.append(p)
assert len(lines)>len(bits)
b=b''
for i,l in enumerate(lines):
 b+=l.encode()+ (b'\r\n' if i<len(bits) and bits[i]=='1' else b'\n')
Path(out).write_bytes(b)
