import sys,re
src,secret,out=sys.argv[1:]
s=open(src).read()
h=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret).group(1)
bits=''.join(f'{int(c,16):04b}' for c in h)
idx=0
paras=[]
for p in [s]:
    words=p.split()
    lines=[]
    while words:
        if True:
            choices=[]
            for n in range(1,min(len(words),22)+1):
                line=' '.join(words[:n])
                if len(line)>=40 and len(line)%2==int(bits[idx%256]):
                    choices.append((abs(len(line)-65),n,line))
            if choices:
                _,n,line=min(choices)
                idx+=1
            else:
                n=1;line=words[0]
        else:
            n=1
            while n<len(words) and len(' '.join(words[:n+1]))<=76:n+=1
            line=' '.join(words[:n])
        lines.append(line);words=words[n:]
    paras.append('\n'.join(lines))
assert idx>=256,idx
open(out,'w').write('\n\n'.join(paras)+'\n')
