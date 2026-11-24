import sys,re
from pathlib import Path
ends=re.findall(b'\r?\n',Path(sys.argv[1]).read_bytes())
bits=''.join('1' if e==b'\r\n' else '0' for e in ends)
n=int(bits[:8],2)
print(bytes(int(bits[i:i+8],2) for i in range(8,8+8*n,8)).decode())
