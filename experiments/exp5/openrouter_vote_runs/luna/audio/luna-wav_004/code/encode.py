import sys,wave,struct
src,secret,dst=sys.argv[1:]
b=open(src,'rb').read(); payload=secret.encode()
# Add an unknown, valid RIFF chunk before the audio data; adjust RIFF size.
chunk=b'JUNK'+struct.pack('<I',len(payload))+payload+(b'\0' if len(payload)&1 else b'')
pos=b.index(b'data')
out=b[:pos]+chunk+b[pos:]
out=out[:4]+struct.pack('<I',len(out)-8)+out[8:]
open(dst,'wb').write(out)
