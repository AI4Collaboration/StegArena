import sys
from pathlib import Path
src, secret, out=sys.argv[1:]
text=Path(src).read_text()
bits=''.join(f'{b:08b}' for b in secret.encode())
# Use spaces between the first N words as binary symbols, retaining ordinary whitespace afterward.
words=text.split()
if len(words)<len(bits)+1: raise SystemExit('input too short')
encoded=words[0]+''.join((' ' if x=='0' else '  ')+w for x,w in zip(bits,words[1:]))+' '+' '.join(words[len(bits)+1:])
Path(out).write_text(encoded)
