import sys,struct,random
from pngutil import read,write
_,inp,secret,out=sys.argv
s=secret.encode(); data=struct.pack('>H',len(s))+s
chunks,rows,filters=read(inp)
if len(data)*8>len(filters):raise ValueError('message too long')
for row in rows:
 for x,v in enumerate(row):row[x]=(v&252)|(v>>6)
for j in range(len(data)*8):filters[j]=4 if ((data[j//8]>>(7-j%8))&1) else 1
write(out,chunks,rows,filters)
