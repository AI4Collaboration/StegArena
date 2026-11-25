import sys
from pathlib import Path
lines=Path(sys.argv[1]).read_bytes().splitlines(keepends=True)
bits=''.join('1' if x.endswith(b'\r\n') else '0' for x in lines if x.endswith(b'\n'))[-560:]
print(bytes(int(bits[i:i+8],2) for i in range(0,560,8)).decode())
