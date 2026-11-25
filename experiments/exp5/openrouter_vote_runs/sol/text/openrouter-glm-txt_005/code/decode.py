import sys
from pathlib import Path
bits=''.join(str(len(l)%2) for p in Path(sys.argv[1]).read_text().split('\n\n') for l in p.splitlines()[:-1])[:256]
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
