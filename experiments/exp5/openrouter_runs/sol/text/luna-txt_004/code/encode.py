import sys,re
src,secret,dst=sys.argv[1:]
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m:raise ValueError('Invalid secret')
text=re.sub(r'flag\{[^}]*\}', '',open(src).read()).rstrip()
bits=''.join(f'{x:08b}' for x in bytes.fromhex(m[1]))
# Wrap at a fixed display width; retain platform newline variants.
lines=[]
for p in text.splitlines():
 while len(p)>18:lines.append(p[:18]);p=p[18:]
 lines.append(p)
if len(lines)<256:raise ValueError('Insufficient source')
with open(dst,'wb') as f:
 for i,line in enumerate(lines):f.write(line.encode()+ (b'\r\n' if i<256 and bits[i]=='1' else b'\n'))
