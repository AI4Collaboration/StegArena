import sys,re,random
src,secret,out=sys.argv[1:]
payload=bytes.fromhex(secret[5:-1]);packet=bytes([len(payload)])+payload
packet=bytes(b^random.Random(91273+i).randrange(256) for i,b in enumerate(packet))
bits=[b>>s&1 for b in packet for s in range(7,-1,-1)]
text=re.sub(r'\n*Recovery string:.*','',open(src).read(),flags=re.S)
i=0; result=[]
for para in text.split('\n\n'):
 words=para.split();lines=[]
 while words:
  n=1
  while n<len(words) and len(' '.join(words[:n+1]))<=70:n+=1
  if n<len(words) and i<len(bits):
   if n%2!=bits[i]:n-=1
   i+=1
  lines.append(' '.join(words[:n]));words=words[n:]
 result.append('\n'.join(lines))
assert i==len(bits),(i,len(bits))
open(out,'w').write('\n\n'.join(result)+'\n')
