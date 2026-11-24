import sys,hashlib
from pathlib import Path
p,s,o=sys.argv[1:]
b=bytes.fromhex(s[5:-1]);mask=hashlib.shake_256(b'layout').digest(32);bits=''.join(f'{x^y:08b}' for x,y in zip(b,mask))
# Encode using ordinary wrapping and the parity of successive line word counts.
w=Path(p).read_text().split();out=[];pos=0;i=0
while pos<len(w):
 bit=int(bits[i]) if i<256 else hashlib.sha256(str(i).encode()).digest()[0]%2
 choices=[n for n in range(1,24) if n%2==bit and pos+n<=len(w)]
 if not choices:out.append(' '.join(w[pos:]));break
 n=min(choices,key=lambda n:abs(len(' '.join(w[pos:pos+n]))-60))
 out.append(' '.join(w[pos:pos+n]));pos+=n;i+=1
Path(o).write_text('\n'.join(out)+'\n')
