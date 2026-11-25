import sys, base64
inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
data = base64.b64encode(secret.encode()).decode()
bits = ''.join(f'{b:08b}' for b in data.encode()) + '0'*8
text = open(inp).read()
words = text.split(' ')
res=[]
bi=0
for w in words:
    if bi < len(bits) and bits[bi]=='1':
        w = w + '\u200b'
    bi+=1
    res.append(w)
open(outp,'w').write(' '.join(res))
