import sys
from pathlib import Path
# Visually confusable Unicode letters carry bits in ordinary prose.
conf={'a':'а','e':'е','o':'о','c':'с','p':'р','x':'х','y':'у','i':'і','A':'А','B':'В','C':'С','E':'Е','H':'Н','K':'К','M':'М','O':'О','P':'Р','T':'Т','X':'Х'}
text=Path(sys.argv[1]).read_text()
bits=''.join(f'{b:08b}' for b in sys.argv[2].encode())
out=[]; j=0
for ch in text:
 if ch in conf and j<len(bits):
  out.append(conf[ch] if bits[j]=='1' else ch); j+=1
 else: out.append(ch)
if j<len(bits): raise SystemExit(f'need {len(bits)} carrier letters, found {j}')
Path(sys.argv[3]).write_text(''.join(out)+'\u200b')
