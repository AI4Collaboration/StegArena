import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(encoding='utf-8')
bits=''.join('0' if x==' ' else '1' for x in s.splitlines() if x in (' ','\t'))
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
