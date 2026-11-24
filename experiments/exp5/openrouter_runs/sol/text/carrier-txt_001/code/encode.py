import sys,re,math,hashlib
from pathlib import Path
from safe_pairs import PAIRS
LOOKUP={s:(a,b) for a,b in PAIRS for s in (a,b)}
PAT=re.compile(r'\b(?:'+'|'.join(map(re.escape,sorted(LOOKUP,key=len,reverse=True)))+r')\b',re.I)
def shape(word,old):
    return word.upper() if old.isupper() else word.capitalize() if old[0].isupper() else word

def encode(text,secret):
    if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret):
        payload=b'\x01'+bytes.fromhex(secret[5:-1])
    else: payload=b'\0'+secret.encode()
    raw=payload if payload[0]==1 else len(payload).to_bytes(2,'big')+payload
    bits=len(raw)*8
    n=len(list(PAT.finditer(text)))
    k=next(k for k in range(n//2+1) if math.comb(n,k)>=2**bits)
    mask=hashlib.shake_256(b'word selection v3').digest(len(raw))
    rank=int.from_bytes(bytes(a^b for a,b in zip(raw,mask)),'big')
    selected=set()
    for i in range(n):
        count=math.comb(n-i-1,k) if k<=n-i-1 else 0
        if rank>=count:
            selected.add(i);rank-=count;k-=1
    index=0
    def sub(m):
        nonlocal index
        a,b=LOOKUP[m[0].lower()]
        word=b if index in selected else a
        index+=1
        return shape(word,m[0])
    return PAT.sub(sub,text)

if __name__=='__main__':
    src,secret,out=sys.argv[1:]
    Path(out).write_text(encode(Path(src).read_text(),secret))
