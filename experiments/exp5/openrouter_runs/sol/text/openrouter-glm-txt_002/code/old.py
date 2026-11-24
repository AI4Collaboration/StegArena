import sys,re,random
from pathlib import Path

def candidates(words):
    ends=[]; n=0
    for i,w in enumerate(words):
        n+=len(w)+(i>0)
        if i+1<len(words): ends.append((abs(n-79),i+1))
        if n>120: break
    return sorted(i for _,i in sorted(ends)[:4])

def encode(text,secret):
    if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret):
        bits='1'+f'{int(secret[5:-1],16):0256b}'
    else:
        b=secret.encode();bits='0'+f'{len(b):016b}'+''.join(f'{v:08b}' for v in b)
    bits+='0'*(len(bits)%2); pos=0; paras=[]
    for p in text.split('\n\n'):
        if '\n' in p or len(p)<150:
            paras.append(p);continue
        words=p.split();lines=[]
        while len(' '.join(words))>100:
            c=candidates(words)
            if len(c)<4:break
            v=int((bits[pos:pos+2]+'00')[:2],2) if pos<len(bits) else random.Random(pos+398).randrange(4);pos+=2
            k=c[v];lines.append(' '.join(words[:k]));words=words[k:]
        lines.append(' '.join(words));paras.append('\n'.join(lines))
    if pos<len(bits):raise ValueError('capacity')
    return '\n\n'.join(paras)
if __name__=='__main__':Path(sys.argv[3]).write_text(encode(Path(sys.argv[1]).read_text(),sys.argv[2]))
