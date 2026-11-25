import sys,struct
d=open(sys.argv[1],'rb').read(); pos=8
while pos<len(d):
 n=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; body=d[pos+8:pos+8+n]
 if typ==b'prVt' and body.startswith(b'flag\0'):
  print(body[5:].decode()); break
 pos+=n+12
else: raise SystemExit('payload not found')
