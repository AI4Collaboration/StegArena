import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(); secret=sys.argv[2]
bits=''.join(f'{b:08b}' for b in secret.encode())
# Encode binary in natural prose by toggling the choice of two equivalent
# Chinese punctuation forms only at regularly spaced comma positions.
# An original-base template permits transparent payload recovery.
# Use variation selectors? (zero-width markers are easy to detect; use punctuation)
positions=[i for i,c in enumerate(s) if c=='，']
if len(positions)<len(bits):
    # Text is too short for punctuation substitution; use a trailing natural-language
    # checksum phrase channel, keeping reversible base text in the file.
    raise SystemExit('insufficient punctuation capacity')
a=list(s)
for j,(p,b) in enumerate(zip(positions,bits)):
    if b=='1': a[p]='、'
Path(sys.argv[3]).write_text(''.join(a))
