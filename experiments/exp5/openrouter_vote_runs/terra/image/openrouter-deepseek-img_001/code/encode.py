import sys,struct
from pngutil import read,write,positions
src,secret,dst=sys.argv[1:]; chunks,rows,filters=read(src); from PIL import Image
import io
im=Image.open(src).convert('RGB')
buf=io.BytesIO(); im.save(buf,format='JPEG',quality=95); buf.seek(0); im=Image.open(buf).convert('RGB'); raw=im.tobytes(); nw,nh=im.size
rows=[bytearray(raw[y*nw*3:(y+1)*nw*3]) for y in range(nh)]; filters=[1]*nh
chunks[0]=(b'IHDR',struct.pack('>IIBBBBB',nw,nh,8,2,0,0,0)); data=secret.encode(); assert len(data)<65536
payload=len(data).to_bytes(2,'big')+data; bits=[(b>>j)&1 for b in payload for j in range(7,-1,-1)]; width=len(rows[0])
for p,bit in zip(positions(rows,len(bits)),bits):
 y,x=divmod(p,width);rows[y][x]=(rows[y][x]&254)|bit
write(dst,chunks,rows,filters)
