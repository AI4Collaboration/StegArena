import sys, hashlib
from pathlib import Path
k = bytes.fromhex('0420f54484c9d173703e4bc532022cc88f65bfb47343223da02318e1b64db74c1bb93d8b796a723e577950771fa07f456701d75031c47e6bcd54eacf32e480873645148797db')
b = Path(sys.argv[1]).read_bytes()
h = hashlib.shake_256(b).digest(len(k))
print(bytes(x ^ y for x,y in zip(k,h)).decode())
