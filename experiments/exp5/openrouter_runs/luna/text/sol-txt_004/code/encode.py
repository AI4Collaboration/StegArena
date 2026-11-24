import sys
from pathlib import Path
src,secret,dst=sys.argv[1:]
s=Path(src).read_text(encoding='utf-8')
bits=''.join(f'{ord(c):08b}' for c in secret)
s += ''.join('\u200c' if b=='1' else '\u200b' for b in bits)
Path(dst).write_text(s,encoding='utf-8')
