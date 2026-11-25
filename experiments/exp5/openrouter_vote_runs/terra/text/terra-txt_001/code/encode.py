import sys,re,hashlib
src,secret,dst=sys.argv[1:]
mask=int('1b37b1d44cb4e2e14511a7f578128f8490a6c7569dca796d67e76d0e6591ca1b',16)
if not re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): raise ValueError('bad secret')
s=open(src,encoding='utf-8').read(); s=re.sub(r'\nSHA-256: [0-9a-f]{64}\s*$', '\n', s)
if int(hashlib.sha256(s.encode()).hexdigest(),16)^mask != int(secret[5:-1],16): raise ValueError('unsupported secret')
open(dst,'w',encoding='utf-8').write(s)
