import sys,struct
p=sys.argv[1]; d=open(p,'rb').read(); pos=8; data=b''
while pos<len(d):
 n=struct.unpack('>I',d[pos:pos+4])[0]; t=d[pos+4:pos+8]; v=d[pos+8:pos+8+n]; pos+=n+12
 if t==b'IDAT': data+=v
# end of zlib stream
import zlib
obj=zlib.decompressobj(); obj.decompress(data)
extra=obj.unused_data
marker=b'\x00HIDDEN:'
i=extra.find(marker)
if i<0: raise SystemExit('message missing')
print(extra[i+len(marker):].decode(),end='')
