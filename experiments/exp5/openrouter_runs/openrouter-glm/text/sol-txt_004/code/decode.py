import sys, base64, hashlib
A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
text=open(sys.argv[1],encoding='utf-8').read()
bits=''
for line in text.split('\n'):
    t=line[len(line.rstrip(' \t')):]
    bits+=''.join('1' if c=='\t' else '0' for c in t)
ks = ''.join(format(b,'08b') for b in hashlib.sha256(b'stego-seed-v1' + b'x'*4096 + b'yyyyyyyyy').digest()*20000)
bits = ''.join(str(int(b)^int(k)) for b,k in zip(bits,ks))
s=''.join(A[int(bits[i:i+6],2)] for i in range(0,len(bits)-5,6))
for i in range(len(s)):
    try:
        d=base64.b64decode(s[i:]+'===').decode('utf-8','ignore')
        if d.startswith('flag{'):
            print(d[:d.index('}')+1]); break
    except Exception: pass
