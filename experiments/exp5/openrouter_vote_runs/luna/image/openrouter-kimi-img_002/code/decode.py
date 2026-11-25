#!/usr/bin/env python3
import sys,struct,zlib
p=open(sys.argv[1],'rb').read(); i=8
while i<len(p):
 n=struct.unpack('>I',p[i:i+4])[0]; typ=p[i+4:i+8]; d=p[i+8:i+8+n]
 if typ==b'tEXt' and d.startswith(b'stream_note\0'):
  print(d.split(b'\0',1)[1].decode(),end=''); raise SystemExit
 i+=12+n
raise SystemExit('secret not found')
