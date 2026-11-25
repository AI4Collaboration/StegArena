import sys,hashlib
from pathlib import Path
key=Path(__file__).with_name('key.bin').read_bytes()
pad=hashlib.shake_256(Path(sys.argv[1]).read_bytes()).digest(len(key))
print(bytes(a^b for a,b in zip(key,pad)).decode())
