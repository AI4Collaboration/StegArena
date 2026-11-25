import sys
from codec import data_chunk,positions
source,secret,out=sys.argv[1:]
payload=secret.encode('utf-8')
if len(payload)>65535: raise ValueError('secret too long')
b=bytearray(open(source,'rb').read()); offset,size=data_chunk(b)
msg=len(payload).to_bytes(2,'big')+payload
bits=''.join(f'{v:08b}' for v in msg)
bits += '0'*(-len(bits)%7)
it=positions((len(bits)//7)*127,size//2)
for k in range(0,len(bits),7):
    idx=[offset+2*next(it) for _ in range(127)]
    syndrome=0
    for j,p in enumerate(idx,1):
        if b[p]&1: syndrome ^= j
    flip=syndrome ^ int(bits[k:k+7],2)
    if flip: b[idx[flip-1]] ^= 1
open(out,'wb').write(b)
