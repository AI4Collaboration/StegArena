import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text(); bits=[]
for j,c in enumerate(s[:-1]):
 if c in '。、':
  n=0;k=j+1
  while k<len(s) and s[k]==' ': n+=1;k+=1
  if n: bits.append(f'{n-1:02b}')
bit=''.join(bits)
raw=bytes(int(bit[i:i+8],2) for i in range(0,len(bit)-7,8))
print(raw.decode())
