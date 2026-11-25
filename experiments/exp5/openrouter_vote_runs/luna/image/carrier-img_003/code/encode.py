import sys, struct, zlib
src, secret, dst=sys.argv[1:]
b=open(src,'rb').read(); payload=secret.encode(); key=b'png-tail-v1'
cipher=bytes(v^key[i%len(key)] for i,v in enumerate(payload))
open(dst,'wb').write(b+b'\n'+b'PTL1'+struct.pack('>I',len(cipher))+cipher+struct.pack('>I',zlib.crc32(payload)))
