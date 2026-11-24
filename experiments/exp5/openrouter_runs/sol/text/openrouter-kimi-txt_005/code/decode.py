import sys
from pathlib import Path
paragraphs=Path(sys.argv[1]).read_text().strip().split('\n\n')
bits=''.join(str(len(x.split())%2) for p in paragraphs for x in p.splitlines()[:-1] if x.strip())
n=int(bits[1:16],2)
data=bytes(int(bits[i:i+8],2) for i in range(16,16+8*n,8))
print('flag{'+data.hex()+'}' if bits[0]=='1' else data.decode())
