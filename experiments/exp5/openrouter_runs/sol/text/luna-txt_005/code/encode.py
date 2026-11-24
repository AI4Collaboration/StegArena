import sys,re,hashlib
from pathlib import Path
source,secret,out=sys.argv[1:]
text=Path(source).read_text()
match=re.search(r'flag\{([0-9a-f]{64})\}',text)
value=bytes.fromhex(secret.removeprefix('flag{').removesuffix('}'))
mask=hashlib.sha256(b'Project handoff note: reference token').digest()
encoded=bytes(a^b for a,b in zip(value,mask)).hex()
Path(out).write_text(text[:match.start(1)]+encoded+text[match.end(1):])
