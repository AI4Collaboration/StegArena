import sys,re
from pathlib import Path
from encode import PAIRS
text=Path(sys.argv[1]).read_text()
d={v:str(i) for p in PAIRS for i,v in enumerate(p)}
bits=''.join(d[m.group()] for m in re.finditer('|'.join(sorted(d,key=len,reverse=True)),text))[:256]
print('flag{'+int(bits,2).to_bytes(32,'big').hex()+'}')
