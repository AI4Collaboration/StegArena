import sys,re,base64
from pathlib import Path
s=Path(sys.argv[1]).read_text()
m=re.search(r'https://docs\.google\.com/document/d/1([A-Za-z0-9_-]{43})/edit',s)
if not m: raise ValueError('No document link')
print('flag{' + base64.urlsafe_b64decode(m.group(1)+'=').hex() + '}')
