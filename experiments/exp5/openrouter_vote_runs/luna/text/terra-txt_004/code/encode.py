import sys
src,secret,out=sys.argv[1:]; t=open(src,encoding='utf-8').read(); d=secret.encode(); bits=''.join(f'{x:08b}' for x in len(d).to_bytes(2,'big')+d)
# Encode in ordinary inter-sentence spacing (one vs two ASCII spaces).
import re
parts=re.split(r'(?<=[。！？、，；：])',t)
if len(parts)-1<len(bits): raise SystemExit('capacity')
r=[]
for i,p in enumerate(parts):
 r.append(p)
 if i<len(bits): r.append(('  ' if bits[i]=='1' else ' '))
open(out,'w',encoding='utf-8').write(''.join(r))
