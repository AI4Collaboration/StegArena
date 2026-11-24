import sys,re,zlib
src,secret,out=sys.argv[1:]
s=re.sub(r'\n*Reference identifier:.*','',open(src).read())
p=b'\x01'+bytes.fromhex(secret[5:-1]) if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret) else b'\x00'+zlib.compress(secret.encode())
bits=''.join(f'{b:08b}' for b in len(p).to_bytes(2,'big')+p)
pos=0;result=[]
for para in s.split('\n\n'):
    words=para.split()
    while words:
        choices=[i for i in range(1,min(len(words),25)+1) if 25<=len(' '.join(words[:i]))<=65]
        choices=[i for i in choices if i<len(words)]
        if len(choices)>=2:
            bit=int(bits[pos]) if pos<len(bits) else 0
            i=next((i for i in reversed(choices) if i%2==bit),choices[-1])
            if pos<len(bits):pos+=1
        else:i=len(words)
        result.append(' '.join(words[:i]));words=words[i:]
    result.append('')
assert pos==len(bits),(pos,len(bits))
open(out,'w').write('\n'.join(result)+'\n')
