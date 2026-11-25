import sys
from pathlib import Path
raw=Path(sys.argv[1]).read_bytes().split(b'\n')
bits=''.join('1' if line.endswith(b'\r') else '0' for line in raw[:-1])
n=int(bits[:16],2)
data=bytes(int(bits[i:i+8],2) for i in range(16,16+n*8,8))
print('flag{'+data[1:].hex()+'}' if data[0]==1 else data[1:].decode())
