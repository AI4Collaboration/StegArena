import sys,struct
from pathlib import Path
s=Path('/workspace/code/encode.py').read_text(); exec(s[:s.index('def main')])
w,h,bpp,rows,filters=parse(open(sys.argv[1],'rb').read()); ps=positions(w*h*3,10000); vals=[]
for p in ps:
 y=p//(w*3); q=p%(w*3); x=q//3*bpp+q%3; vals.append(rows[y][x]&1)
def get(n):
 b=bytes(sum(vals[i*8+j]<<(7-j) for j in range(8)) for i in range(n)); del vals[:n*8]; return b
assert get(3)==b'SP1'; n=struct.unpack('>H',get(2))[0]; print(get(n).decode())
