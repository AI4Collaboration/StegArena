import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(encoding='utf-8')
bits=''.join('0' if c=='\u200b' else '1' for c in s if c in '\u200b\u2060')
b=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8))
print(b.decode())
