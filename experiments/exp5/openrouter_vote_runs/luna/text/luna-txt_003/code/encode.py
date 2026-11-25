import sys
from pathlib import Path
src,secret,out=sys.argv[1:]; s=Path(src).read_text(); bits=''.join(f'{x:08b}' for x in secret.encode()); Path(out).write_text(s+'\n'+'\n'.join('\t' if b=='1' else ' ' for b in bits))
