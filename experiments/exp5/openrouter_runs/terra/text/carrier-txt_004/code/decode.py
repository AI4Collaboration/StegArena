import sys
from pathlib import Path
lines=Path(sys.argv[1]).read_text(encoding='ascii').splitlines()[1:]
bits=''.join('1' if len(x)==65 else '0' for x in lines)
n=int(bits[:16],2);data=bytes(int(bits[i:i+8],2) for i in range(16,16+n*8,8))
print('flag{'+data[1:].hex()+'}' if data[0]==1 else data[1:].decode())
