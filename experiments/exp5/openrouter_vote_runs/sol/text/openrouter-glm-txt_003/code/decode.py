import sys,re
from pathlib import Path
s=Path(sys.argv[1]).read_text()
bits=''.join('1' if m.group(1) else '0' for m in re.finditer(r'[，。；：](\u200b?)',s))
b=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8));n=int.from_bytes(b[:2],'big')
print('flag{'+b[3:2+n].hex()+'}')
