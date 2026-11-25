import sys,re
from pathlib import Path
s=Path(sys.argv[1]).read_text(encoding='utf-8')
bits=''.join('1' if len(m.group(1))==2 else '0' for m in re.finditer(r'[.!?]( +)',s))
data=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8))
print(data.split(b'}',1)[0].decode()+'}',end='')
