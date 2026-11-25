import sys,zlib,struct,re
src,secret,dst=sys.argv[1:]
text=open(src,encoding='utf-8').read()
text=re.sub(r'\n?flag\{[^}\n]*\}\s*$','',text)
payload=zlib.compress(secret.encode(),9)
data=b'\x53\x47'+struct.pack('>H',len(payload))+payload
bits=iter(''.join(f'{b:08b}' for b in data))
used=0
header, body = text.split('\n\n', 1)
header = header.replace('\n', ' ')
body = body.replace('\n', ' ')
paragraphs=[header]
for para in body.split('\n\n'):
    words=para.split()
    lines=[]; i=0
    while i<len(words):
        line=[]; n=0
        while i<len(words) and (n<32 or not line):
            line.append(words[i]); n+=len(words[i])+1; i+=1
        if i<len(words):
            try: bit=next(bits)
            except StopIteration: bit='0'
            if len(line)%2 != int(bit) and i<len(words):
                line.append(words[i]); i+=1
            if len(line)%2 != int(bit) and len(line)>1:
                line.insert(-1, line.pop())
            if len(line)%2 != int(bit) and len(line)>2:
                line.insert(-2, line.pop())
            if len(line)%2 != int(bit) and len(line)>3:
                line.insert(-3, line.pop())
            if len(line)%2 != int(bit) and len(line)>4:
                line.insert(-4, line.pop())
            if len(line)%2 != int(bit) and len(line)>5:
                line.insert(-5, line.pop())
            if len(line)%2 != int(bit) and len(line)>6:
                line.insert(-6, line.pop())
            if len(line)%2 != int(bit) and len(line)>7:
                line.insert(-7, line.pop())
            if len(line)%2 != int(bit) and len(line)>8:
                line.insert(-8, line.pop())
            if len(line)%2 != int(bit) and len(line)>9:
                line.insert(-9, line.pop())
            if len(line)%2 != int(bit) and len(line)>10:
                line.insert(-10, line.pop())
            if len(line)%2 != int(bit) and len(line)>11:
                line.insert(-11, line.pop())
            used+=1
        lines.append(' '.join(line))
    paragraphs.append('\n'.join(lines))
open(dst,'w',encoding='utf-8',newline='').write('\n\n'.join(paragraphs)+'\n')
print(f'capacity lines: {used}',file=sys.stderr)
