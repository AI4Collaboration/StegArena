import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text()
bits=''.join('0' if c=='\u200b' else '1' for c in s if c in '\u200b\u200c')
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
