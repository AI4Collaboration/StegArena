import sys,re,zlib,random
from pathlib import Path

def choices(words):
    n=0; opts=[]
    for i,w in enumerate(words):
        n+=len(w)+(i>0)
        if n>=60 and n<=90 and i+1<len(words):opts.append((abs(n-80),i+1))
        if n>90:break
    opts=sorted(opts)[:4]
    k=4 if len(opts)>=4 else 2 if len(opts)>=2 else 1
    return sorted(x[1] for x in opts[:k])
def payload(secret):
    if re.fullmatch(r'flag\{[0-9a-f]+\}',secret) and len(secret[5:-1])%2==0: return b'F'+bytes.fromhex(secret[5:-1])
    return b'Z'+zlib.compress(secret.encode(),9)
def encode(source,secret):
    data=payload(secret)
    if len(data)>255:raise ValueError('Too long')
    bits=''.join(f'{b:08b}' for b in bytes([len(data)])+data)
    pos=0; rng=random.Random(32985); paras=source.split('\n\n');out=[paras[0]]
    for para in paras[1:]:
        if '\n' in para or len(para)<120:out.append(para);continue
        words=para.split();lines=[]
        while words:
            opts=choices(words); k=(len(opts).bit_length()-1) if opts else 0
            if k:
                b=''
                for _ in range(k):
                    b += bits[pos] if pos<len(bits) else str(rng.randrange(2));pos+=1
                count=opts[int(b,2)]
            else:
                count=0;n=0
                for w in words:
                    nxt=n+len(w)+bool(count)
                    if nxt>80 and count:break
                    n=nxt;count+=1
            lines.append(' '.join(words[:count])); words=words[count:]
        out.append('\n'.join(lines))
    if pos<len(bits): raise ValueError(f'Insufficient capacity {pos}/{len(bits)}')
    return '\n\n'.join(out)
if __name__=='__main__':Path(sys.argv[3]).write_text(encode(Path(sys.argv[1]).read_text(),sys.argv[2]))
