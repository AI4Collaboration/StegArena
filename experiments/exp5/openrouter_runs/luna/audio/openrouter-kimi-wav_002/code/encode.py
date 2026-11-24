import sys,struct,zlib
src,secret,dst=sys.argv[1:]
b=open(src,'rb').read(); payload=secret.encode()
# Payload carried in a trailing RIFF-compatible ancillary chunk (not audio samples).
chunk=b'sTeG'+struct.pack('<I',len(payload))+payload
if len(payload)&1: chunk+=b'\0'
out=bytearray(b+chunk)
# Correct top-level RIFF extent so ordinary decoders can traverse the ancillary chunk.
out[4:8]=struct.pack('<I',len(out)-8)
open(dst,'wb').write(out)
