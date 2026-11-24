import sys,hashlib,re
from pathlib import Path
src,secret,dst=sys.argv[1:]
text=Path(src).read_text(); text='\n'.join(x.rstrip(' \t') for x in text.splitlines())+'\n'
m=re.fullmatch(r'flag\{([0-9a-f]+)\}',secret)
payload=(b'\1'+bytes.fromhex(m.group(1))) if m and len(m.group(1))%2==0 else b'\0'+secret.encode()
payload=bytes([len(payload)])+payload
stream=hashlib.shake_256(text.encode()).digest(len(payload)); bits=''.join(f'{a^b:08b}' for a,b in zip(payload,stream))
lines=[]
for line in text.splitlines():
 while len(line)>15:
  p=15
  while p>8 and line[p-1].isascii() and line[p].isascii() and line[p-1].isalnum() and line[p].isalnum(): p-=1
  lines.append(line[:p]); line=line[p:]
 lines.append(line)
if len(lines)<len(bits): raise ValueError('secret too long')
output=b''
for i,line in enumerate(lines):
 output+=line.encode()+ (b'\r\n' if i<len(bits) and bits[i]=='1' else b'\n')
Path(dst).write_bytes(output)
