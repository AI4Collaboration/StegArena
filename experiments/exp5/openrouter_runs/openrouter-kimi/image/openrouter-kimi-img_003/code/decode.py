import sys,hashlib,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent)); from encode import readpng
w,h,bpp,p=readpng(sys.argv[1]); rng=random.Random(731942); pos=rng.sample(range(len(p)),70*8)
v=bytes(sum(((p[pos[i*8+j]]>>3)&1)<<(7-j) for j in range(8)) for i in range(70)); key=hashlib.sha256(b'alpine-2025-key').digest(); print(bytes(x^key[i%len(key)] for i,x in enumerate(v)).decode())
