import sys,re,textwrap
from pathlib import Path
src,secret,dst=sys.argv[1:]
m=re.fullmatch(r'flag\{([0-9a-f]+)\}',secret)
data=(b'\x01'+bytes.fromhex(m.group(1))) if m and len(m.group(1))%2==0 else b'\x00'+secret.encode()
bits=f'{len(data):016b}'+''.join(f'{b:08b}' for b in data)
paragraphs=[x.strip() for x in Path(src).read_text().splitlines() if x.strip()]
lines=[]
for p in paragraphs:
 lines.extend(textwrap.wrap(p,width=65,break_long_words=False,break_on_hyphens=False)); lines.append('')
if len(lines)<len(bits): raise ValueError('insufficient cover')
out=b''
for i,line in enumerate(lines):
 out+=line.encode()+ (b'\r\n' if i<len(bits) and bits[i]=='1' else b'\n')
Path(dst).write_bytes(out)
