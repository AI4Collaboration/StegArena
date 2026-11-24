import re,sys
from pathlib import Path
src,secret,out=sys.argv[1:]
s=Path(src).read_text()
s,n=re.subn(r'(?<=Reference token: )flag\{[^}\n]+\}', lambda m: secret, s, count=1)
if n!=1: raise ValueError('reference token not found')
Path(out).write_text(s)
