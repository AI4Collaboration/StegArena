import sys,re,unicodedata,random
src,secret,out=sys.argv[1:]; s=open(src,encoding='utf-8').read(); s=re.sub(r'\nflag\{[0-9a-f]+\}\s*$', '\n',s); s=unicodedata.normalize('NFC',s)
if not re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): raise ValueError('expected a 256-bit flag')
bits=''.join(f'{x:08b}' for x in bytes.fromhex(secret[5:-1])); pos=[i for i,c in enumerate(s) if c in 'äöüÄÖÜ']; random.Random(831).shuffle(pos)
if len(pos)<len(bits): raise ValueError('insufficient text')
a=list(s)
for p,b in zip(pos,bits):
 if b=='1': a[p]=unicodedata.normalize('NFD',a[p])
open(out,'w',encoding='utf-8').write(''.join(a))
