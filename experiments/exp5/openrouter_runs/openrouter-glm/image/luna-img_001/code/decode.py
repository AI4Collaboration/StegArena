import sys, zlib, struct
d=open(sys.argv[1],'rb').read()
pos=8
while pos<len(d):
    ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; data=d[pos+8:pos+8+ln]
    if typ==b'IDAT':
        raw = zlib.decompress(data)
        i = raw.find(b'\x00\x00\x00\x00flag{')
        if i>=0:
            j = i+4
            print(raw[j:raw.index(b'}', j)+1].decode())
    pos+=12+ln
