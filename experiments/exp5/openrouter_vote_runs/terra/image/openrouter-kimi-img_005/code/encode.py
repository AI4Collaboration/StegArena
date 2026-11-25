import sys,struct
from pngutil import read,write,positions
w,h,p,c=read(sys.argv[1]); secret=sys.argv[2].encode()
if secret.startswith(b'flag{') and secret.endswith(b'}'):
 try:
  x=bytes.fromhex(secret[5:-1].decode()); data=bytes([128+len(x)])+x
 except ValueError: data=bytes([len(secret)])+secret
else: data=bytes([len(secret)])+secret
if len(data)>128: raise ValueError('message too long')
for i,idx in enumerate(positions(len(p),len(data)*8)):
 p[idx]=(p[idx]&254)|((data[i//8]>>(7-i%8))&1)
write(sys.argv[3],w,h,p,c)
