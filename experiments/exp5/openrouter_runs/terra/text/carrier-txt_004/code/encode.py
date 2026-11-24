import sys,base64
from pathlib import Path
src,secret,dst=sys.argv[1:]
s=Path(src).read_bytes()
data=secret.encode()
if secret.startswith('flag{') and secret.endswith('}'):
 try:data=b'\1'+bytes.fromhex(secret[5:-1])
 except ValueError:data=b'\0'+data
else:data=b'\0'+data
bits=''.join(f'{b:08b}' for b in len(data).to_bytes(2,'big')+data)
b=base64.b64encode(s).decode()
if len(b)<len(bits):raise ValueError('insufficient input')
# Encode each bit as the placement of a soft wrap after the next block.
parts=[]; i=0
for bit in bits:
 n=65 if bit=='1' else 64
 parts.append(b[i:i+n]);i+=n
parts.extend(b[j:j+64] for j in range(i,len(b),64))
Path(dst).write_text('International exchange document (UTF-8, base64-encoded):\n'+'\n'.join(parts)+'\n',encoding='ascii')
