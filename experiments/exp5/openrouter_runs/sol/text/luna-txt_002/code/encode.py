import sys,hashlib
from pathlib import Path
src,secret,out=sys.argv[1:]
payload=bytes.fromhex(secret.removeprefix('flag{').removesuffix('}'));bits=''.join(f'{b:08b}' for b in payload)
text=Path(src).read_text().split('Öffentlich angegebener Prüfwert:')[0]
words=text.split();lines=[];pos=0
while words:
    candidates=[]
    for n in range(1,min(40,len(words))+1):
        line=' '.join(words[:n]); width=len(line)
        if pos>=len(bits) or hashlib.sha256(line.encode()).digest()[0]%2==int(bits[pos]): candidates.append((abs(width-65),n,line))
    if not candidates:raise RuntimeError('No line')
    _,n,line=min(candidates);lines.append(line);del words[:n];pos+=1
if pos<len(bits):raise RuntimeError('Not enough text')
Path(out).write_text('\n'.join(lines)+'\n')
