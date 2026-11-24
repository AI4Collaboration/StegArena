import sys,re,random,hashlib
src,secret,out=sys.argv[1:];s=open(src).read();r=random.Random(91871)
p=b'\x01'+bytes.fromhex(secret[5:-1]) if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret) else b'\x00'+secret.encode()
p=len(p).to_bytes(2,'big')+p
p=bytes(v^hashlib.sha256(str(i).encode()).digest()[0] for i,v in enumerate(p))
bits=''.join(f'{v:08b}' for v in p);k=0;paras=[]
for para in s.split('\n'):
    w=para.split();lines=[]
    while len(' '.join(w))>75:
        bit=int(bits[k]) if k<len(bits) else r.randrange(2)
        candidates=[]
        for n in range(1,len(w)):
            length=len(' '.join(w[:n]))
            if 40<=length<=80 and length%2==bit:candidates.append((n,length))
            if length>80:break
        if not candidates:
            n=1
            while n<len(w) and len(' '.join(w[:n]))<=100:n+=1
            lines.append(' '.join(w[:n]));w=w[n:];continue
        target=r.randint(48,65)
        n,_=min(candidates,key=lambda x:abs(x[1]-target))
        lines.append(' '.join(w[:n]));w=w[n:];k+=1
    lines.append(' '.join(w));paras.append('\n'.join(lines))
if k<len(bits):raise ValueError((k,len(bits)))
open(out,'w').write('\n\n'.join(paras)+'\n')
