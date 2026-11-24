import sys,re
src,secret,out=sys.argv[1:]
s=open(src).read()
ru='абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
lat=['a','b','v','g','d','e','yo','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','kh','ts','ch','sh','shch','','y',"'",'e','yu','ya']
table=dict(zip(ru,lat));table.update({a.upper():b.capitalize() for a,b in zip(ru,lat)})
s=''.join(table.get(c,c) for c in s)
assert re.fullmatch(r'flag\{[0-9a-f]+\}',secret)
payload=bytes.fromhex(secret[5:-1]); payload=bytes([len(payload)])+payload
bits=''.join(f'{b:08b}' for b in payload); at=0
paras=[]
for para in s.split('\n\n'):
    if '\n' in para or len(para)<110:
        paras.append(para); continue
    words=para.split(); lines=[]
    while len(' '.join(words))>95:
        opts=[]
        for n in range(1,len(words)):
            line=' '.join(words[:n])
            if len(line)>120:break
            if at<len(bits) and len(line)%2!=int(bits[at]):continue
            opts.append((abs(len(line)-78),n,line))
        _,n,line=min(opts)
        lines.append(line);words=words[n:];at+=1
    lines.append(' '.join(words));paras.append('\n'.join(lines))
assert at>=len(bits),(at,len(bits))
open(out,'w').write('\n\n'.join(paras))
