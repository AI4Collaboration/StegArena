import sys,re
from pathlib import Path
s = Path(sys.argv[1]).read_text(encoding='utf-8')
m = re.search(r'flag\{[0-9a-f]+\}', s)
if not m: raise ValueError('Identifier not found')
print(m.group())
