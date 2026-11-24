import sys,re,hashlib
from pathlib import Path
text=Path(sys.argv[1]).read_text()
value=bytes.fromhex(re.search(r'flag\{([0-9a-f]{64})\}',text)[1])
mask=hashlib.sha256(b'Project handoff note: reference token').digest()
print('flag{'+bytes(a^b for a,b in zip(value,mask)).hex()+'}')
