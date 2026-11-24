import sys, struct
d=open(sys.argv[1],'rb').read()
pos=8
while pos+8<=len(d):
    ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; data=d[pos+8:pos+8+ln]
    if typ==b'IDAT':
        # decompress as much as possible; trailing bytes are the secret
        import zlib
        do=zlib.decompressobj()
        do.decompress(data)
        rest=do.unused_data
        print(rest.decode()); sys.exit(0)
    pos+=12+ln
