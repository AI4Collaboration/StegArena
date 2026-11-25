import sys
from pathlib import Path
import unicodedata
src, secret, out = sys.argv[1:]
s=Path(src).read_text()
# Append encoded bits using zero-width characters.
bits=''.join(f'{b:08b}' for b in secret.encode())
s += ''.join('\u200b' if b=='0' else '\u200c' for b in bits)
Path(out).write_text(s)
