import sys,re
from pathlib import Path
s=Path(sys.argv[1]).read_text(); m=re.search(r'SHA-256 checksum of the baseline survey archive against the following value before importing it: ([0-9a-f]{64})\.',s)
if not m: raise ValueError('Checksum not found')
print('flag{'+m.group(1)+'}')
