import sys,re,random
from pathlib import Path
text=Path(sys.argv[1]).read_text(); secret=sys.argv[2]
compact=bool(re.fullmatch(r'flag\{[0-9a-f]+\}',secret)) and len(secret[5:-1])%2==0
payload=bytes.fromhex(secret[5:-1]) if compact else secret.encode()
bits=str(int(compact))+f'{len(payload):016b}'+''.join(f'{b:08b}' for b in payload)
i=0; out=[]
for para in text.split('\n\n'):
    words=para.split(); lines=[]
    while words:
        n=1
        width=random.Random(len(words)*17+len(para)).randint(58,78)
        while n<len(words) and len(' '.join(words[:n+1]))<=width:n+=1
        if n<len(words) and n>1 and True:
            if n%2!=int(bits[i] if i<len(bits) else str(random.Random(i).randrange(2))):n-=1
            i+=1
        lines.append(' '.join(words[:n])); words=words[n:]
    out.append('\n'.join(lines))
assert i>=len(bits),(i,len(bits))
Path(sys.argv[3]).write_text('\n\n'.join(out)+'\n')
