import sys,re
from pathlib import Path
s=Path(sys.argv[1]).read_text()
h=''
for m in re.finditer(r'第\d+回 \| (\d+) \| (\d+) \| (\d+) \| (\d+)',s):
 h+=''.join(format(int(x)-20,'x') for x in m.groups())
print('flag{'+h+'}')
