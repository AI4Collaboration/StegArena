import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text().splitlines(); bits=''.join('1' if x=='\t' else '0' for x in s[-576:]); print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode(),end='')
