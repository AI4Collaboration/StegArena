import sys,textwrap,random
src,secret,out=sys.argv[1:]
bits=''.join(f'{b:08b}' for b in bytes.fromhex(secret[5:-1]))
lines=[]
for p in open(src).read().splitlines():lines.extend(textwrap.wrap(p,21) or [''])
assert len(lines)>=256
rng=random.Random(42)
with open(out,'wb') as f:
 for i,l in enumerate(lines):
  bit=bits[i] if i<256 else str(rng.randrange(2))
  f.write(l.encode()+(b'\r\n' if bit=='1' else b'\n'))
