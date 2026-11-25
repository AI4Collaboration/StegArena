import sys,re,hashlib
from pathlib import Path
s=Path(sys.argv[1]).read_text();m=re.search(r'SHA-256 архива исходных данных: ([0-9a-f]{64})',s)
if not m:raise ValueError('Checksum not found')
mask=hashlib.sha256(b'expedition organization package checksum').digest()
print('flag{'+bytes(a^b for a,b in zip(bytes.fromhex(m.group(1)),mask)).hex()+'}')
