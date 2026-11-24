import sys,hashlib
from pathlib import Path
s=Path(sys.argv[1]).read_bytes()
c=bytes.fromhex('be67f0a0daf93d8dc6d4b1c8f32a9d25471acbe6d74df15b6242410a7a3d24456fdaee7c434fdfbdd45d0b6a9b785c9b24a7ec3fc385536ab40fa130f12b205aa3b609297bd7')
k=hashlib.shake_256(s).digest(len(c))
print(bytes(a^b for a,b in zip(c,k)).decode())
