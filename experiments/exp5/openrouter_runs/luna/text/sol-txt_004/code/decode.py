import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(encoding='utf-8')
bits=''.join('1' if c=='\u200c' else '0' for c in s if c in '\u200b\u200c')
print(''.join(chr(int(bits[i:i+8],2)) for i in range(0,len(bits),8)))
