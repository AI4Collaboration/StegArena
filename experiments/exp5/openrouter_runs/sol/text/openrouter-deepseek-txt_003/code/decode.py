import sys,hashlib
from encode import matches,PAIRS
ms=list(matches(open(sys.argv[1]).read()));ms=[ms[i*len(ms)//256] for i in range(256)];bits=''.join(str(next(p for p in PAIRS if m[0] in p).index(m[0])) for m in ms);data=bytes(int(bits[i:i+8],2) for i in range(0,256,8));data=bytes(a^b for a,b in zip(data,hashlib.sha256(b'lexical').digest()));print('flag{'+data.hex()+'}')
