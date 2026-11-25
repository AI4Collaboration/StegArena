import sys,re
src,secret,out=sys.argv[1:]
payload=bytes.fromhex(secret[5:-1])
data=len(payload).to_bytes(2,'big')+payload
bits=[(b>>s)&3 for b in data for s in (6,4,2,0)]
text=open(src).read(); paragraphs=text.split('\n\n'); result=[]; i=0
for para in paragraphs:
    if '\n' in para or len(para)<100:
        result.append(para); continue
    words=para.split(); lines=[]
    while len(words)>=22:
        target=bits[i] if i<len(bits) else 0
        n=min(range(6,min(22,len(words))),key=lambda n: (0 if n%4==target else 1000)+abs(len(' '.join(words[:n]))-78))
        lines.append(' '.join(words[:n])); words=words[n:]; i+=1
    if words: lines.append(' '.join(words))
    result.append('\n'.join(lines))
assert i>=len(bits),(i,len(bits))
open(out,'w').write('\n\n'.join(result)+'\n')
