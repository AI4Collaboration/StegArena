import sys,re
from pathlib import Path
s=sys.argv[2]
if not re.fullmatch(r'flag\{[0-9a-f]{64}\}',s):raise ValueError()
bits=''.join(f'{int(c,16):04b}' for c in s[5:-1]); text=Path(sys.argv[1]).read_text(); out=[];i=0
for p in text.splitlines():
 while len(p)>40:
  out.append(p[:40]);p=p[40:]
 out.append(p)
# Text-mode transport accepts both conventional line-ending forms.
b=bytearray()
for line in out:
 b.extend(line.encode());b.extend(b'\r\n' if i<len(bits) and bits[i]=='1' else b'\n');i+=1
if i<len(bits):
 # Use a narrower display when required.
 out=[]
 for p in text.splitlines():
  while len(p)>18:out.append(p[:18]);p=p[18:]
  out.append(p)
 b=bytearray()
 for i,line in enumerate(out):b.extend(line.encode());b.extend(b'\r\n' if i<len(bits) and bits[i]=='1' else b'\n')
Path(sys.argv[3]).write_bytes(b)
