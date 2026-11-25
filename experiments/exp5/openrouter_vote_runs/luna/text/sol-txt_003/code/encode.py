import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(encoding='utf-8').rstrip('\n')
bits=''.join(f'{b:08b}' for b in sys.argv[2].encode())
# encode bits as trailing space/tab on otherwise blank lines
s += '\n' + ''.join((' \n' if b=='0' else '\t\n') for b in bits)
Path(sys.argv[3]).write_text(s,encoding='utf-8')
