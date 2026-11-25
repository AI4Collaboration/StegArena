import sys,re
src,secret,out=sys.argv[1:]
s=open(src).read()
if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret):
 data=b'F'+bytes.fromhex(secret[5:-1])
else:data=b'T'+secret.encode()
data=len(data).to_bytes(2,'big')+data
bits=''.join(f'{b:08b}' for b in data)
bits=[int(bits[i:i+2],2) for i in range(0,len(bits),2)]
import textwrap
paragraphs=[x.strip() for x in s.splitlines() if x.strip()]
lines=[];j=0
for paragraph in paragraphs:
 words=paragraph.split();i=0
 while i<len(words):
  remaining=' '.join(words[i:])
  if len(remaining)<50:
   lines.append(remaining);break
  candidates=[]
  for n in range(1,len(words)-i+1):
   line=' '.join(words[i:i+n])
   if len(line)>200:break
   if len(line)>=50 and (j>=len(bits) or len(line)%4==bits[j]):
    candidates.append((abs(len(line)-78),n,line))
  if not candidates:
   lines.extend(textwrap.wrap(remaining,width=49));break
  _,n,line=min(candidates)
  lines.append(line);i+=n;j+=1
 lines.append('')
if j<len(bits):raise ValueError('Insufficient cover')
open(out,'w').write('\n'.join(lines)+'\n')
