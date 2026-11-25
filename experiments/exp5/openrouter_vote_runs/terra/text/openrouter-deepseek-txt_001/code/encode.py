import sys,zlib,re,textwrap
src,secret,out=sys.argv[1:]
m=re.fullmatch(r'flag\{([0-9a-f]+)\}',secret)
if m and len(m[1])%2==0: data=bytes.fromhex(m[1]); mode=1
else: data=zlib.compress(secret.encode(),9); mode=0
bits=f'{mode:01b}{len(data):015b}'+''.join(f'{b:08b}' for b in data)
s=open(src).read(); parts=s.split('\n\n'); parts=[textwrap.fill(p,width=48) if len(p)>100 and '\n' not in p else p for p in parts];s='\n\n'.join(parts)
# Line endings retain their ordinary appearance in text viewers.
positions=[m.start() for m in re.finditer(r'(?<!\n)\n(?!\n)',s)];
if len(positions)<len(bits): raise ValueError('insufficient lines')
chosen={positions[i] for i,b in enumerate(bits) if b=='1'}
with open(out,'wb') as f: f.write(''.join(('\r\n' if i in chosen else c) for i,c in enumerate(s)).encode())
