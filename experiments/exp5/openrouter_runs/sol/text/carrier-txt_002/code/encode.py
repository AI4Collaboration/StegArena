import sys,re
from pathlib import Path
src,secret,out=sys.argv[1:]
bits=''.join(f'{x:08b}' for x in bytes.fromhex(re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)[1]))
pos=0; result=[]
for para in Path(src).read_text().split('\n\n'):
    words=para.split(); lines=[]
    while len(' '.join(words))>86:
        choices=[]
        for n in range(1,len(words)):
            length=len(' '.join(words[:n]))
            if length>86:break
            if length>=54 and (pos>=len(bits) or length%2==int(bits[pos])):
                choices.append((abs(length-72),n))
        if not choices: raise ValueError('wrap')
        _,n=min(choices);lines.append(' '.join(words[:n])); words=words[n:];pos+=1
    lines.append(' '.join(words));result.append('\n'.join(lines))
if pos<256:raise ValueError(pos)
Path(out).write_text('\n\n'.join(result))
