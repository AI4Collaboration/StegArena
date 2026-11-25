import sys
from pathlib import Path
bits=''
for para in Path(sys.argv[1]).read_text().strip().split('\n\n'):
 lines=para.splitlines()
 for i,line in enumerate(lines[:-1]):
  words=' '.join(lines[i:]).split()
  choices=sorted((abs(len(' '.join(words[:n]))-76),n) for n in range(1,min(len(words),20)))[:4]
  choices=sorted(n for _,n in choices)
  bits+=f'{choices.index(len(line.split())):02b}' 
bits=bits[:256]
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
