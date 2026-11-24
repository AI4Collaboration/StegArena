from pathlib import Path
import sys,hashlib
lines=Path(sys.argv[1]).read_bytes().split(b'\n')[:-1]
bits=''.join('1' if l.endswith(b'\r') else '0' for l in lines)
b=bytes(int(bits[i:i+8],2) for i in range(0,256,8))
print('flag{'+bytes(x^y for x,y in zip(b,hashlib.shake_256(b'layout-v2').digest(32))).hex()+'}')
