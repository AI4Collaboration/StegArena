import sys
from pathlib import Path
ls=Path(sys.argv[1]).read_bytes().split(b'\n')
bits=''.join('1' if l.endswith(b'\r') else '0' for l in ls[:256])
print('flag{'+hex(int(bits,2))[2:].zfill(64)+'}')
