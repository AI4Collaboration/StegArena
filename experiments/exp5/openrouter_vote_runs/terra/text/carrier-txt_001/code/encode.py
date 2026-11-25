import sys,re,zlib
from pathlib import Path
src,secret,out=sys.argv[1:]
if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): payload=b'\x01'+bytes.fromhex(secret[5:-1])
else: payload=b'\x00'+zlib.compress(secret.encode())
data=len(payload).to_bytes(2,'big')+payload
bits=''.join(f'{b:08b}' for b in data);bits+= '0'*(-len(bits)%5)
text=Path(src).read_text(); spaces=list(re.finditer(r'(?<=[a-z]) (?=[a-z])',text)); selected=set()
for i in range(0,len(bits),5):selected.add(i//5*32+int(bits[i:i+5],2))
if max(selected)>=len(spaces):raise ValueError('insufficient capacity')
for i in sorted(selected,reverse=True): p=spaces[i].start();text=text[:p]+'\u00a0'+text[p+1:]
Path(out).write_text(text)
