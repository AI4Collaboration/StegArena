import sys
from pngutil import read,save,positions
chunks,rows,filters=read(sys.argv[1]); msg=sys.argv[2].encode(); assert len(msg)<=8190
payload=len(msg).to_bytes(2,'big')+msg; width=len(rows[0]); pos=positions(rows)
for i in range(len(payload)*8):
 p=pos[i]; y,x=divmod(p,width); rows[y][x]=(rows[y][x]&254)|((payload[i//8]>>(7-i%8))&1)
save(sys.argv[3],chunks,rows,filters)
