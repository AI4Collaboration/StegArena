import sys,zlib
s=open(sys.argv[1],encoding='utf-8').read(); secret=sys.argv[2].encode(); data=(b'\x01'+bytes.fromhex(secret[5:-1].decode())) if secret.startswith(b'flag{') and secret.endswith(b'}') and len(secret)==70 else b'\x00'+zlib.compress(secret,9); data=len(data).to_bytes(2,'big')+data
bits=''.join(f'{x:08b}' for x in data); j=0; out=[]
for pi,p in enumerate(s.split('\n\n')):
 if pi<2 or '\n' in p: out.append(p);continue
 w=p.split(); lines=[]
 while len(' '.join(w))>75:
  candidates=sorted((abs(len(' '.join(w[:k]))-62),k) for k in range(1,len(w)) if 45<=len(' '.join(w[:k]))<=80)
  if len(candidates)<2:
   k=min(range(1,len(w)),key=lambda k:abs(len(' '.join(w[:k]))-62))
  else:
   k=candidates[int(bits[j]) if j<len(bits) else 0][1]; j+=1
  lines.append(' '.join(w[:k]));w=w[k:]
 out.append('\n'.join(lines+[' '.join(w)]))
if j<len(bits):raise ValueError((j,len(bits)))
open(sys.argv[3],'w',encoding='utf-8').write('\n\n'.join(out))
