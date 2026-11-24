import sys
from pathlib import Path
from encode import LOOK,RX
s=Path(sys.argv[1]).read_text()
bits=''.join(str(LOOK[m[0]].index(m[0])) for m in RX.finditer(s))[:256]
assert len(bits)==256
print('flag{'+f'{int(bits,2):064x}'+'}')
