import sys,re,hashlib
from pathlib import Path
text=Path(sys.argv[1]).read_text()
secret=sys.argv[2]
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('secret format')
key=hashlib.sha256(b'course-public-reference-v1').digest()
c=bytes(a^b for a,b in zip(bytes.fromhex(m[1]),key)).hex()
text=re.sub(r'flag\{[0-9a-f]{64}\}', 'flag{'+c+'}',text)
Path(sys.argv[3]).write_text(text)
