import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(encoding='utf8'); bits=''.join('1' if c.isupper() else '0' for c in s if c.isalpha())[:560]
print(bytes(int(bits[i:i+8],2) for i in range(0,560,8)).decode(),end='')
