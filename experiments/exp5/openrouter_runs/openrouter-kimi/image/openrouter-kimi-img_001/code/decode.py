import sys,struct
from encode import readpng,crypt,positions
w,h,nc,p=readpng(open(sys.argv[1],'rb').read()); pos=positions(len(p),16); n=struct.unpack('>H',crypt(bytes(sum(((p[pos[i*8+j]]&1)<<(7-j)) for j in range(8)) for i in range(2))))[0]; pos=positions(len(p),(n+2)*8); data=crypt(bytes(sum(((p[pos[i*8+j]]&1)<<(7-j)) for j in range(8)) for i in range(n+2))); print(data[2:].decode())
