import sys,struct,random
from pngutil import read,write
src,secret,dst=sys.argv[1:]; data=secret.encode(); payload=struct.pack('>H',len(data))+data
chunks,rows,filters=read(src);bits=[(v>>i)&1 for v in payload for i in range(7,-1,-1)];assert len(bits)<=len(rows)
pos=random.Random(72939184).sample(range(len(rows)),len(bits));choices=dict(zip(pos,bits))
write(dst,chunks,rows,filters,choices)
