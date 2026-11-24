import sys,re
src,secret,out=sys.argv[1:];s=open(src,encoding='utf8').read();s=re.sub(r'\n\s*flag\{[0-9a-f]+\}\s*$', '',s)
m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('expected 256-bit flag')
bits=bin(int(m.group(1),16))[2:].zfill(256);idx=0;parts=s.split('\n\n');outparts=parts[:2]
for para in parts[2:]:
 words=para.split();lines=[]
 while len(' '.join(words))>82:
  options=[];length=0
  for i,w in enumerate(words):
   length+=len(w)+(i>0)
   if i+1<len(words):options.append((abs(length-69),i+1))
   if length>90:break
  options=sorted(n for _,n in sorted(options)[:2])
  if len(options)<2:break
  n=options[int(bits[idx])] if idx<len(bits) else min(options,key=lambda z:abs(len(' '.join(words[:z]))-69))
  idx+=idx<len(bits);lines.append(' '.join(words[:n]));words=words[n:]
 lines.append(' '.join(words));outparts.append('\n'.join(lines))
if idx<256:raise ValueError('too short')
open(out,'w',encoding='utf8').write('\n\n'.join(outparts)+'\n')
