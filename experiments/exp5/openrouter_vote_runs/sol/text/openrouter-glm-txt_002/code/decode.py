import sys
from pathlib import Path
bits=''
for para in Path(sys.argv[1]).read_text().strip().split('\n\n'):
    lines=para.splitlines()
    for a,b in zip(lines,lines[1:]):
        bits+=str(len(a.split())%2)
compact=int(bits[0]); n=int(bits[1:17],2)
data=bytes(int(bits[i:i+8],2) for i in range(17,17+8*n,8))
print('flag{'+data.hex()+'}' if compact else data.decode())
