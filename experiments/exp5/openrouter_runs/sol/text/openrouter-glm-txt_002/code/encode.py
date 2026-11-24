import sys,textwrap,hashlib,random
from pathlib import Path
text=Path(sys.argv[1]).read_text();secret=sys.argv[2].encode();secret=bytes.fromhex(sys.argv[2][5:-1]); mask=hashlib.shake_256(b'layout-v2').digest(32);bits=''.join(f'{x^y:08b}' for x,y in zip(secret,mask))
lines=[]
for p in text.split('\n\n'):
    lines.extend(textwrap.wrap(p,width=72,replace_whitespace=False) if '\n' not in p else p.split('\n'))
    lines.append('')
assert len(lines)>=len(bits)
out=b''
for i,l in enumerate(lines):out+=l.encode()+ (b'\r\n' if (bits[i]=='1' if i<len(bits) else random.Random(i+71).randrange(2)==1) else b'\n')
Path(sys.argv[3]).write_bytes(out)
