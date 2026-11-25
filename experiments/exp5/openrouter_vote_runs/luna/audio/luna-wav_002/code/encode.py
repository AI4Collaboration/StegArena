import sys,wave,struct
src,secret,dst=sys.argv[1:]
b=bytearray(open(src,'rb').read()); msg=secret.encode(); key=b'covert-audio-key-2026'
c=bytes(x^key[i%len(key)] for i,x in enumerate(msg))
# opaque data in a valid RIFF private chunk
chunk=b'cOVR'+struct.pack('<I',len(c))+c
if len(c)&1: chunk+=b'\0'
b.extend(chunk); b[4:8]=struct.pack('<I',len(b)-8)
open(dst,'wb').write(b)
