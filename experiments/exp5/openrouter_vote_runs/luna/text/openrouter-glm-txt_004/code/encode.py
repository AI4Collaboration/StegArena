import sys
from pathlib import Path
src,secret,out=sys.argv[1:]
data=Path(src).read_bytes().rstrip(b'\n')
bits=''.join(f'{b:08b}' for b in secret.encode())
Path(out).write_bytes(data+b'\n\n'+b'\n'+b''.join(b'\r\n' if x=='1' else b'\n' for x in bits))
