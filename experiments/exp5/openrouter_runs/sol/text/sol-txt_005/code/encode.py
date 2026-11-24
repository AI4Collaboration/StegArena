import sys,textwrap,hashlib
src,secret,out=sys.argv[1:]
paras=[x.strip() for x in open(src).read().splitlines() if x.strip()]
lines=[]
for p in paras:lines.extend(textwrap.wrap(p,width=70));lines.append('')
key=hashlib.sha256(b'layout').digest();data=bytes(a^b for a,b in zip(bytes.fromhex(secret[5:-1]),key));bits=''.join(f'{x:08b}' for x in data)
with open(out,'wb') as f:
 for i,line in enumerate(lines):f.write(line.encode()+ (b'\r\n' if i<len(bits) and bits[i]=='1' else b'\n'))
