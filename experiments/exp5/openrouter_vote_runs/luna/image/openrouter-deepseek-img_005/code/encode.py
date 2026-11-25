import sys,struct,zlib
src,secret,dst=sys.argv[1:]; b=bytearray(open(src,'rb').read()); pos=8
# add data in PNG ancillary private chunk, valid CRC
payload=secret.encode(); typ=b'npAg'; chunk=struct.pack('>I',len(payload))+typ+payload+struct.pack('>I',zlib.crc32(typ+payload)&0xffffffff)
while pos<len(b):
 n=struct.unpack('>I',b[pos:pos+4])[0]
 if b[pos+4:pos+8]==b'IEND': break
 pos+=n+12
b[pos:pos]=chunk
open(dst,'wb').write(b)
