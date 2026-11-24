import sys
from pathlib import Path
bits=''.join(str(len(line)%2) for p in Path(sys.argv[1]).read_text().split('\n\n') for line in p.splitlines()[:-1])[:256]
print('flag{'+int(bits,2).to_bytes(32,'big').hex()+'}')
