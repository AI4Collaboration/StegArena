import sys,re
src,secret,out=sys.argv[1:]
s=' '.join(open(src).read().split())
if re.fullmatch(r'flag\{[0-9a-f]+\}',secret):
 data=bytes.fromhex(secret[5:-1]); mode=1
else:data=secret.encode();mode=0
bits=f'{mode:01b}{len(data):015b}'+''.join(f'{x:08b}' for x in data)
i=0; lines=[]
for para in s.split('\n'):
 words=para.split(); line=''
 while words:
  if i<len(bits):
   candidates=[]; t=''
   for k,w in enumerate(words):
    t+=(' ' if t else '')+w
    if len(t)>500:break
    if k+1<len(words) and len(t)>=10 and len(t)%2==int(bits[i]):candidates.append((abs(len(t)-66),k+1,t))
   if candidates:
    _,n,t=min(candidates);lines.append(t);words=words[n:];i+=1;continue
  lines.append(' '.join(words));break
 if not para:lines.append('')
if i<len(bits):raise ValueError((i,len(bits)))
open(out,'w').write('\n'.join(lines)+'\n')
