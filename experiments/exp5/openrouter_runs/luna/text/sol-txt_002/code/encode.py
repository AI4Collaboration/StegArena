import sys,re
src,secret,out=sys.argv[1:]
s=open(src,encoding='utf-8').read()
secret=secret.encode(); bits=''.join(f'{b:08b}' for b in len(secret).to_bytes(2,'big')+secret)
# normalize whitespace, channel in single/double spaces between ordinary words
words=s.split()
if len(words)-1 < len(bits): raise SystemExit('insufficient capacity')
chunks=[]
for i,w in enumerate(words):
 chunks.append(w)
 if i<len(words)-1: chunks.append('  ' if i<len(bits) and bits[i]=='1' else ' ')
open(out,'w',encoding='utf-8').write(''.join(chunks))
