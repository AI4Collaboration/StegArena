import sys,hashlib
from pathlib import Path
pad=hashlib.sha256(Path(sys.argv[1]).read_bytes()).digest()
key=bytes.fromhex('0039c15d71766a3ed832345f481866beb18d1234e3f77d112a8d7527242c452b5531c6096c79613e83626d534f1832ede38c1239bfa024462d82257d7d2b45795666c4586b3c')
print(bytes(c^pad[i%len(pad)] for i,c in enumerate(key)).decode())
