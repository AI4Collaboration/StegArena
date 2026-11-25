import sys
src,secret,dst=sys.argv[1:]
b=bytearray(open(src,'rb').read()); payload=secret.encode()+b'\0'; info=b'ICMT'+len(payload).to_bytes(4,'little')+payload
if len(payload)&1:info+=b'\0'
chunk=b'LIST'+len(info).to_bytes(4,'little')+info
# Place metadata before audio data, preserving valid RIFF chunk layout.
b[36:36]=chunk; b[4:8]=(len(b)-8).to_bytes(4,'little')
open(dst,'wb').write(b)
