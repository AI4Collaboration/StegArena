import sys
from pathlib import Path
b=Path(sys.argv[1]).read_bytes(); tail=b[b.rfind(b'\n\n')+3:]
lines=tail.splitlines(keepends=True)
bits=''.join('1' if x==b'\r\n' else '0' for x in lines if x in (b'\r\n',b'\n'))
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
