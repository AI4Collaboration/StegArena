import sys,difflib
from common import candidates
orig=open('/workspace/input/input.txt',encoding='utf8').read(); msg=open(sys.argv[1],encoding='utf8').read(); c=list(candidates(orig))[:256]
# Align unchanged segments using deterministic full original context.
pos=0; cursor=0; bits=[]
for i,(a,b,alt) in enumerate(c):
 prefix=orig[cursor:a]
 if not msg.startswith(prefix,pos): raise ValueError('unexpected text')
 pos+=len(prefix); o=orig[a:b]
 if msg.startswith(o,pos): bits.append('0'); pos+=len(o)
 elif msg.startswith(alt,pos): bits.append('1'); pos+=len(alt)
 else: raise ValueError('unexpected substitution')
 cursor=b
print('flag{'+bytes(int(''.join(bits[i:i+8]),2) for i in range(0,256,8)).hex()+'}')
