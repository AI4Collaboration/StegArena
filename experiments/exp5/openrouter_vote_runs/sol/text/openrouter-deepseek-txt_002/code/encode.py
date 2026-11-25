import sys
src,secret,out=sys.argv[1:]; b=bytes.fromhex(secret[5:-1]); bits=''.join(f'{x:08b}' for x in bytes([len(b)])+b); k=0; result=[]
for p in open(src).read().split('\n\n'):
 words=p.split(); lines=[]
 while words:
  n=1
  while n<len(words) and len(' '.join(words[:n+1]))<=68:n+=1
  if n<len(words) and k<len(bits):
   if n%2!=int(bits[k]):
    n-=1
   k+=1
  lines.append(' '.join(words[:n]));words=words[n:]
 result.append('\n'.join(lines))
assert k==len(bits)
open(out,'w').write('\n\n'.join(result)+'\n')
