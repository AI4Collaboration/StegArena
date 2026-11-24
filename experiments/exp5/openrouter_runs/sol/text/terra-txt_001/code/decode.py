import sys,hashlib
from pathlib import Path
lines=Path(sys.argv[1]).read_text().splitlines()[:256]
bits=''.join(str(len(l.split())%2) for l in lines)
b=bytes(int(bits[i:i+8],2) for i in range(0,256,8));mask=hashlib.shake_256(b'layout').digest(32)
print('flag{'+bytes(x^y for x,y in zip(b,mask)).hex()+'}')
