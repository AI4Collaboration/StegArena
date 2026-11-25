import sys,zlib,re,textwrap
from pathlib import Path
src,secret,out=sys.argv[1:]
m=re.fullmatch(r'(.*?)([0-9a-f]{32,})([^0-9a-f]*)',secret)
if m and len(m[2])%2==0: p=b'H'+bytes([len(m[1].encode()),len(m[3].encode())])+m[1].encode()+m[3].encode()+bytes.fromhex(m[2])
else: p=b'Z'+zlib.compress(secret.encode(),9)
b=len(p).to_bytes(2,'big')+p
bits=[(x>>s)&3 for x in b for s in (6,4,2,0)]; i=0; result=[]
for para in Path(src).read_text().split('\n\n'):
 if '\n' in para: result.append(para); continue
 if i>=len(bits): result.append(textwrap.fill(para,width=70)); continue
 words=para.split(); lines=[]
 while i<len(bits):
  lens=[]; length=0
  for j,w in enumerate(words):
   length+=len(w)+(j>0)
   if 40<=length<=100 and j+1<len(words): lens.append((abs(length-70),j+1))
   if length>100: break
  picks=sorted(n for _,n in sorted(lens)[:4])
  if len(picks)<4: break
  n=picks[bits[i]]; i+=1; lines.append(' '.join(words[:n])); words=words[n:]
 if words:
  lines.append(textwrap.fill(' '.join(words),width=70) if i==len(bits) else ' '.join(words))
 result.append('\n'.join(lines))
if i<len(bits): raise ValueError('too short')
Path(out).write_text('\n\n'.join(result))
