import sys,re
from pathlib import Path
s=Path('/workspace/base.txt').read_text(); Path(sys.argv[1]).read_text(); m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',sys.argv[2]);
if not m: raise ValueError('Expected hexadecimal flag')
needle='Suppliers collecting measurements must provide usable exports and adequate documentation'
insert='For the initial data exchange, please verify the SHA-256 checksum of the baseline survey archive against the following value before importing it: '+m.group(1)+'. '
assert needle in s
Path(sys.argv[3]).write_text(s.replace(needle,insert+needle))
