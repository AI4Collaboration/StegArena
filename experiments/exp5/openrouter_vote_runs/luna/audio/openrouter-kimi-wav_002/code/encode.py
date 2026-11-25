import sys,struct
src,secret,out=sys.argv[1:]
b=bytearray(open(src,'rb').read())
# standard WAV ancillary LIST/INFO chunk, with a private INAM text value
payload=b'INFO'+b'INAM'+struct.pack('<I',len(secret.encode())+1)+secret.encode()+b'\0'
if len(payload)&1: payload+=b'\0'
chunk=b'LIST'+struct.pack('<I',len(payload))+payload
b.extend(chunk)
b[4:8]=struct.pack('<I',len(b)-8)
open(out,'wb').write(b)
