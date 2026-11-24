import sys,re
src,secret,out=sys.argv[1:]
s=open(src).read()
payload=bytes.fromhex(secret.removeprefix('flag{').removesuffix('}'))
bits=''.join(f'{x:08b}' for x in payload)
import random
rng=random.Random(71)
words=s.split(); lines=[]; i=0; k=0
while i<len(words):
    target=72
    options=[]; j=i; n=0
    while j<len(words):
        n+=len(words[j])+(j>i)
        if n>160: break
        if n>=25 and (k>=len(bits) or n%2==int(bits[k])): options.append((abs(n-target),j+1))
        j+=1
    if options: _,end=min(options)
    else: end=min(i+1,len(words))
    lines.append(' '.join(words[i:end]));i=end;k+=1
assert k>=len(bits)
open(out,'w').write('\n'.join(lines)+'\n')
