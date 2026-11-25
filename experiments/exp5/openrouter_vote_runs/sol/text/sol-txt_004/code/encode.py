import sys,re
from pathlib import Path
src,secret,out=sys.argv[1:]
s='\n'.join(x.rstrip() for x in Path(src).read_text().splitlines())
s=re.sub(r'\n{3,}','\n\n',s)
payload=bytes.fromhex(secret.removeprefix('flag{').removesuffix('}'));bits=''.join(f'{x:08b}' for x in bytes([len(payload)])+payload)
# Sentence wrapping keeps lines short in plain-text mail readers.
parts=re.split('(?<=[、。])',s)
text='\n'.join(x.strip() for x in parts if x.strip())+'\n'
if text.count('\n')<len(bits):
 text='\n'.join(text[i:i+16] for i in range(0,len(text),16))
lines=text.splitlines()
if len(lines)<len(bits):raise ValueError('cover too short')
Path(out).write_bytes(b''.join(line.encode()+ (b'\r\n' if i<len(bits) and bits[i]=='1' else b'\n') for i,line in enumerate(lines)))
