import sys,hashlib
from pathlib import Path
orig=Path('/workspace/input/input.txt').read_text(); orig='\n'.join(x.rstrip(' \t') for x in orig.splitlines())+'\n'
b=Path(sys.argv[1]).read_bytes(); chunks=b.split(b'\n')[:-1]; bits=''.join('1' if line.endswith(b'\r') else '0' for line in chunks)
data=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8)); stream=hashlib.shake_256(orig.encode()).digest(len(data)); data=bytes(a^b for a,b in zip(data,stream)); data=data[1:1+data[0]]
print('flag{'+data[1:].hex()+'}' if data[0]==1 else data[1:].decode())
