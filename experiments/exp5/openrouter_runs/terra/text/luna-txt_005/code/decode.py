import re,sys
from pathlib import Path
s=Path(sys.argv[1]).read_text()
m=re.search(r'^Reference token: (flag\{[^}\n]+\})$', s, re.M)
if not m: raise ValueError('reference token not found')
print(m.group(1))
