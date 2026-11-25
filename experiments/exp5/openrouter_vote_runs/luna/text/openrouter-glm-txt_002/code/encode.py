import sys,re
from pathlib import Path
text=' '.join(Path(sys.argv[1]).read_text().split()); secret=sys.argv[2].encode(); bits=''.join(f'{b:08b}' for b in secret)
words=text.split(); out=[]
for i,w in enumerate(words): out.append(w); out.append('  ' if i<len(bits) and bits[i]=='1' else ' ')
Path(sys.argv[3]).write_text(''.join(out))
