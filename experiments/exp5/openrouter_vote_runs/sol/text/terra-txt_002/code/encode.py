import sys,re
src,secret,out=sys.argv[1:]
s=open(src).read()
if re.fullmatch(r'flag\{[0-9a-f]+\}',secret):
    payload=b'\x01'+bytes.fromhex(secret[5:-1])
else: payload=b'\x00'+secret.encode()
bits=''.join(f'{x:08b}' for x in bytes([len(payload)])+payload)
pos=0
paras=[]
for para in s.split('\n\n'):
    words=para.split(); lines=[]
    while words:
        opts=[]
        for n in range(1,min(len(words),22)+1):
            size=len(' '.join(words[:n]))
            if n<len(words) and (pos>=len(bits) or n%2==int(bits[pos])):
                opts.append((abs(size-60),n))
        if len(' '.join(words))<=68 or not opts:
            lines.append(' '.join(words));break
        n=min(opts)[1]
        lines.append(' '.join(words[:n]));words=words[n:]
        if pos<len(bits):pos+=1
    paras.append('\n'.join(lines))
if pos<len(bits):raise Exception((pos,len(bits)))
open(out,'w').write('\n\n'.join(paras))
