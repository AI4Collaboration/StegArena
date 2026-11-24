import sys, base64, hashlib
A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = base64.b64encode(secret.encode()).decode()
bits = ''.join(format(A.index(c) if c in A else 0,'06b') for c in data)
lines = text.split('\n')
caps = [len(l)-len(l.rstrip(' \t')) for l in lines]
assert sum(caps) >= len(bits), f"not enough capacity {sum(caps)} {len(bits)}"
# keystream from fixed seed
ks = ''.join(format(b,'08b') for b in hashlib.sha256(b'stego-seed-v1' + b'x'*4096 + b'yyyyyyyyy').digest()*20000)
idx=0; res=[]
for l,cap in zip(lines,caps):
    core=l.rstrip(' \t')
    chunk=bits[idx:idx+cap]; idx+=len(chunk)
    chunk += '0'*(cap-len(chunk))
    enc=''.join(str(int(b)^int(k)) for b,k in zip(chunk,ks))
    res.append(core+''.join('\t' if b=='1' else ' ' for b in enc))
open(out,'w',encoding='utf-8').write('\n'.join(res))
