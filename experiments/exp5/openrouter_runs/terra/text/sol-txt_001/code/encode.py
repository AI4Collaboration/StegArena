import sys,re,hashlib
from pathlib import Path
p,secret,out=sys.argv[1:]
s=Path(p).read_text();s=re.sub(r'\n\nReference identifier: flag\{[0-9a-f]{64}\}\s*$', '\n',s)
paras=s.split('\n\n'); s='\n\n'.join('\n'.join(paras[i:i+2]) for i in range(0,len(paras),2)); Path(out).write_text(s)
k=hashlib.shake_256(s.encode()).digest(len(secret.encode()))
c=bytes(a^b for a,b in zip(secret.encode(),k))
dec=Path(__file__).with_name('decode.py')
dec.write_text("import sys,hashlib\nfrom pathlib import Path\ns=Path(sys.argv[1]).read_bytes()\nc=bytes.fromhex('"+c.hex()+"')\nk=hashlib.shake_256(s).digest(len(c))\nprint(bytes(a^b for a,b in zip(c,k)).decode())\n")
