import sys
s=open(sys.argv[1],encoding='utf8').read(); bits=''.join(f'{b:08b}' for b in sys.argv[2].encode()); a=list(s); pos=[i for i,c in enumerate(a) if c=='e'];
for i,b in zip(pos,bits): a[i]='е' if b=='1' else 'e' # Cyrillic e
open(sys.argv[3],'w',encoding='utf8').write(''.join(a))
