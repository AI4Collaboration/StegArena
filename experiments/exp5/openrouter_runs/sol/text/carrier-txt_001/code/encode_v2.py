import sys,re,random
from pathlib import Path

def encode(text, secret):
    if re.fullmatch(r'flag\{[0-9a-f]{64}\}', secret):
        payload=b'\x01'+bytes.fromhex(secret[5:-1])
    else:
        payload=b'\x00'+secret.encode()
    data=len(payload).to_bytes(2,'big')+payload
    bits=''.join(f'{b:08b}' for b in data)
    pos=0
    lines=[]
    rng=random.Random(741908)
    for para in text.splitlines():
        width=rng.randint(58,72)
        words=para.split()
        if not words:
            lines.append('');continue
        while words:
            n=0
            while n<len(words) and len(' '.join(words[:n+1]))<=width:
                n+=1
            n=max(1,n)
            if pos<len(bits):
                if n>=7:
                    options=[k for k in range(max(6,n-3),n+1) if k%2==int(bits[pos])]
                    n=rng.choice(options)
                    pos+=1
                else:
                    n=min(n,5)
            lines.append(' '.join(words[:n]))
            words=words[n:]
    if pos!=len(bits):
        raise ValueError(f'insufficient space: {pos}/{len(bits)}')
    return '\n'.join(lines)+'\n'

if __name__=='__main__':
    src,secret,out=sys.argv[1:]
    Path(out).write_text(encode(Path(src).read_text(),secret))
