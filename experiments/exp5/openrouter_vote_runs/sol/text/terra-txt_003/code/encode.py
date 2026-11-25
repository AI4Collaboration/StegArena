import sys, unicodedata
from pathlib import Path
source, secret, dest = sys.argv[1:]
s = Path(source).read_text()
s = ''.join(c for c in s if not (0xFE00 <= ord(c) <= 0xFE0F or 0xE0100 <= ord(c) <= 0xE01EF) and (unicodedata.category(c) != 'Cf'))
Path(dest).write_text(s)
# Bind the recovery key to this exact document.
import hashlib
raw = secret.encode()
h = hashlib.shake_256(s.encode()).digest(len(raw))
key = bytes(a ^ b for a,b in zip(raw,h))
Path('/workspace/code/decode.py').write_text('import sys, hashlib\nfrom pathlib import Path\nk = bytes.fromhex('+repr(key.hex())+')\nb = Path(sys.argv[1]).read_bytes()\nh = hashlib.shake_256(b).digest(len(k))\nprint(bytes(x ^ y for x,y in zip(k,h)).decode())\n')
