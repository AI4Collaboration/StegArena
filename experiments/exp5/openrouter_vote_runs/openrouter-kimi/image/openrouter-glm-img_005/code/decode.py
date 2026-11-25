import sys, struct, binascii, hashlib
from PIL import Image
import numpy as np
im=Image.open(sys.argv[1]).convert('RGB')
a=np.array(im,dtype=np.uint8).reshape(-1)
rng=np.random.default_rng(0x51A7)
# Read the fixed-size header first, then the remaining payload.
pos=rng.choice(len(a),size=4096,replace=False)
b=np.packbits(a[pos[:64]]&1).tobytes()
b=bytes(x^y for x,y in zip(b,hashlib.shake_256(b'dune-2025').digest(len(b))))
n=struct.unpack('>I',b[:4])[0]
total=(n+8)*8
pos=pos[:total]
data=np.packbits(a[pos]&1).tobytes()
data=bytes(x^y for x,y in zip(data,hashlib.shake_256(b'dune-2025').digest(len(data))))
msg=data[4:4+n]
crc=struct.unpack('>I',data[4+n:8+n])[0]
if binascii.crc32(data[:4+n])&0xffffffff != crc: raise ValueError('checksum mismatch')
sys.stdout.write(msg.decode())
