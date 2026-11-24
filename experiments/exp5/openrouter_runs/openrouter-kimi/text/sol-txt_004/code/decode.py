import sys
from pathlib import Path
bits=''.join('1' if c=='\t' else '0' for line in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines() for c in line[len(line.rstrip(' \t')):])
data=bytes(int(bits[i:i+8],2) for i in range(0,256,8))
print('flag{'+data.hex()+'}')
