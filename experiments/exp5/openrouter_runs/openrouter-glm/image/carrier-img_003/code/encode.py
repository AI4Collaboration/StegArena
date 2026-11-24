import sys, zlib, struct

def read_chunks(d):
    pos=8; chunks=[]
    while pos+8<=len(d):
        ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; data=d[pos+8:pos+8+ln]
        chunks.append([typ,data]); pos+=12+ln
    return chunks

inp,secret,outp=sys.argv[1],sys.argv[2],sys.argv[3]
d=open(inp,'rb').read()
chunks=read_chunks(d)
for c in chunks:
    if c[0]==b'IDAT':
        raw=zlib.decompress(c[1])
        # PNG scanline format: filter byte + filtered pixels
        # find first scanline, unfilter not needed; we just modify raw bytes of first scanline
        # Instead: re-encode with secret embedded in zlib stream via a custom trick:
        pass
# simpler: embed in zlib by using stored (uncompressed) deflate blocks with the secret as literal bytes
# Actually: embed secret in the zlib stream's adler? No. Use zlib dictionary trick:
secret_b=secret.encode()
# Build a zlib stream that, when decompressed, gives original IDAT data, but whose compressed bytes contain the secret
# Trick: use zlib level 0 (stored) and prepend secret as part of... not possible.
# Use a zlib stream with a preset dictionary? PNG ignores it.
# Fallback: put secret inside the IDAT compressed data by compressing with a dictionary containing the secret.
# Decompression without dictionary fails, so instead: append secret bytes to compressed stream after adler - decoder reads them.
for c in chunks:
    if c[0]==b'IDAT':
        c[1]=c[1]+secret_b
        break
out=d[:8]
for typ,data in chunks:
    out+=struct.pack('>I',len(data))+typ+data+struct.pack('>I',zlib.crc32(typ+data)&0xffffffff)
open(outp,'wb').write(out)
