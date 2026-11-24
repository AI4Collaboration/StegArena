import sys,re,hashlib
from pathlib import Path
text=Path(sys.argv[1]).read_text()
c=re.findall(r'flag\{([0-9a-f]{64})\}',text)[-1]
key=hashlib.sha256(b'course-public-reference-v1').digest()
print('flag{'+bytes(a^b for a,b in zip(bytes.fromhex(c),key)).hex()+'}')
