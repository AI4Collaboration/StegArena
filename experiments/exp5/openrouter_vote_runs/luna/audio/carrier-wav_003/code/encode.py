import sys,wave,struct
src,secret,dst=sys.argv[1:]
raw=open(src,'rb').read()
# Preserve audio bit-for-bit and store payload in standard RIFF INFO comment metadata.
assert raw[:4]==b'RIFF' and raw[8:12]==b'WAVE'
payload=b'ICMT'+struct.pack('<I',len(secret.encode()))+secret.encode()
if len(secret.encode())&1: payload+=b'\0'
chunk=b'LIST'+struct.pack('<I',len(payload)+4)+b'INFO'+payload
out=bytearray(raw+chunk)
struct.pack_into('<I',out,4,len(out)-8)
open(dst,'wb').write(out)
