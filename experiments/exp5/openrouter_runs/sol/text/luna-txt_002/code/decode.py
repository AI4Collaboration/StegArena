import sys,hashlib
from pathlib import Path
bits=''.join(str(hashlib.sha256(line.encode()).digest()[0]%2) for line in Path(sys.argv[1]).read_text().splitlines())[:256]
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
