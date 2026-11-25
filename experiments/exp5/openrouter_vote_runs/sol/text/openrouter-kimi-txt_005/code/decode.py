import sys
from pathlib import Path
paras=Path(sys.argv[1]).read_text().split('\n\n')
bits=''.join(str(len(l.split())%2) for p in paras if len(p)>500 for l in p.splitlines()[:-1])
n=int(bits[:16],2); data=bytes(int(bits[i:i+8],2) for i in range(16,16+8*n,8))
print('flag{'+data[1:].hex()+'}' if data[0]==1 else data[1:].decode())
