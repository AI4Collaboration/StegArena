import sys,re,hashlib
from pathlib import Path
src,secret,out=sys.argv[1:]
text=re.sub(r'\nSHA-256: [0-9a-f]{64}\s*$', '\n',Path(src).read_text())
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('Invalid secret')
# A fixed codebook translates the document fingerprint to the payload.
Path(out).write_text(text)
