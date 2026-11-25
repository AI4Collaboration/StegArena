import sys,re,hashlib
p,secret,out=sys.argv[1:]
s=open(p,encoding='utf-8').read()
s=re.sub(r'\n\nReference identifier: flag\{[0-9a-f]{64}\}\s*$', '\n', s)
if not re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): raise ValueError('invalid secret')
key=int('f9edda66c2e23113da7db1f681f40e68e4a9afcf4a524ffdea4fb3cac6b6fd86',16)
h=int.from_bytes(hashlib.sha256(s.encode()).digest(),'big')
bits=f'{int(secret[5:-1],16)^h^key:0256b}'
positions=[m.end() for m in re.finditer(r'[,\.] ',s)]
if len(positions)<256: raise ValueError('input too short')
sel=[positions[i*(len(positions)-1)//255] for i in range(256)]
for pos,bit in reversed(list(zip(sel,bits))):
 if bit=='1': s=s[:pos]+' '+s[pos:]
open(out,'w',encoding='utf-8').write(s)
