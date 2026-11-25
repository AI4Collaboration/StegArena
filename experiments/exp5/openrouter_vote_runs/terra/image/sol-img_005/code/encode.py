import sys,struct,random
from pngutil import read,write,positions
src,secret,dst=sys.argv[1:]; w,h,rows,filters,chunks=read(src)
rows=[bytearray().join(row[i:i+3] for i in range(len(row)-3,-1,-3)) for row in rows[35:-35]]; rows=[row[150:-150] for row in rows]; w-=100; h-=70; filters=filters[10:-10]; chunks=[(t,struct.pack('>IIBBBBB',w,h,8,2,0,0,0) if t==b'IHDR' else d) for t,d in chunks]
if secret.startswith('flag{') and secret.endswith('}'):
 try: payload=b'\x01'+bytes.fromhex(secret[5:-1])
 except ValueError: payload=b'\x00'+secret.encode()
else: payload=b'\x00'+secret.encode()
assert len(payload)<256; payload=bytes([len(payload)])+payload; gen=positions(w*h*3)
for b in payload:
 for shift in range(7,-1,-1):
  x=next(gen); y,i=divmod(x,w*3); rows[y][i]=(rows[y][i]&254)|((b>>shift)&1)
write(dst,w,h,rows,filters,chunks)
