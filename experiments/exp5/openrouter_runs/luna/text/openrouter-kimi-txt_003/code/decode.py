import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text()
bits=''.join('1' if c=='、' else '0' for c in s if c in '，、')
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
