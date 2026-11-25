import sys,hashlib,textwrap
src,secret,out=sys.argv[1:]
s=open(src).read()
bits=''.join(f'{b:08b}' for b in bytes.fromhex(secret.removeprefix('flag{').removesuffix('}')))
pos=0;lines=[]
header=True
for para in s.splitlines():
    if header:
        lines.append(para)
        if not para:header=False
        continue
    if len(para)<120:
        lines.append(para);continue
    words=para.split()
    while words:
        if len(' '.join(words))<60:
            lines.append(' '.join(words));break
        candidates=[]
        for n in range(1,len(words)+1):
            line=' '.join(words[:n])
            if len(line)>180:break
            if len(line)>=60 and (pos>=256 or hashlib.sha256(line.encode()).digest()[0]&1==int(bits[pos])):
                candidates.append((abs(len(line)-72),n,line))
        if not candidates:
            lines.extend(textwrap.wrap(' '.join(words),width=59));break
        _,n,line=min(candidates);lines.append(line);words=words[n:];pos+=1
if pos<256:raise ValueError('too short')
open(out,'w').write('\n'.join(lines)+'\n')
