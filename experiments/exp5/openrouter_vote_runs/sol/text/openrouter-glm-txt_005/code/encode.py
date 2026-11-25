import sys,re,random
from pathlib import Path
src,secret,out=sys.argv[1:]
assert re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret)
bits=''.join(f'{x:08b}' for x in bytes.fromhex(secret[5:-1]))
i=0;paras=[];rng=random.Random(721)
for para in Path(src).read_text().split('\n\n'):
    if len(para)<150:paras.append(para);continue
    words=para.split();lines=[]
    while words:
        candidates=[];n=0
        for j,w in enumerate(words):
            n+=len(w)+(j>0)
            if 15<=n<=140 and j+1<len(words) and (i>=256 or n%2==int(bits[i])):candidates.append((j+1,n))
            if n>140:break
        if candidates:
            target=rng.randint(40,55)
            k,_=min(candidates,key=lambda a:abs(a[1]-target));lines.append(' '.join(words[:k]));words=words[k:];i+=1
        else:lines.append(' '.join(words));words=[]
    paras.append('\n'.join(lines))
assert i>=256
Path(out).write_text('\n\n'.join(paras))
