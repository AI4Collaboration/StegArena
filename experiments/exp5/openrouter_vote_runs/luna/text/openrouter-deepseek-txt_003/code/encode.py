import sys
from pathlib import Path
src,secret,out=sys.argv[1:]
s=Path(src).read_text().replace('\r\n','\n').replace('\n',' ')
bits=''.join(f'{b:08b}' for b in secret.encode())
q,r=divmod(len(s),len(bits)); p=0; result=[]
for i,bit in enumerate(bits):
 n=q+(i<r); result.append(s[p:p+n]+ ('\r\n' if bit=='1' else '\n')); p+=n
Path(out).write_bytes(''.join(result).encode())
