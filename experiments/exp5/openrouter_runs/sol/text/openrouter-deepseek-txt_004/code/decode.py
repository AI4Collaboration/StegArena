import sys,hashlib
from pathlib import Path
s=Path(sys.argv[1]).read_text().split('--- | --- | --- | ---\n')[-1]
p=bytes(int(x.split('|')[2])%256 for x in s.splitlines() if '|' in x)
k=hashlib.sha256(b'estimate').digest()
print('flag{'+bytes(a^b for a,b in zip(p,k)).hex()+'}')
