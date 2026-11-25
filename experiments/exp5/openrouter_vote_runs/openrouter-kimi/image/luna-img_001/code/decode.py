import sys,hashlib
sys.path.insert(0,'/workspace/code')
from encode import readpng,select
w,h,bpp,data=readpng(sys.argv[1]); ps=select(data,w,h,bpp,36*8)
out=bytes(sum((data[p*bpp+2]&1)<<(7-j) for j,p in enumerate(ps[i:i+8])) for i in range(0,len(ps),8))
msg=out[:-4]; assert hashlib.sha256(msg).digest()[:4]==out[-4:]
if len(msg)==32: print('flag{'+msg.hex()+'}')
else: print(msg[1:].decode())
