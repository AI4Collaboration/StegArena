import sys, struct, zlib, hashlib, binascii

def main():
    src, secret, dst = sys.argv[1:4]
    data = open(src, 'rb').read(); pos = 8; before = bytearray(data[:8]); after = bytearray(); stream = b''
    while pos < len(data):
        n = struct.unpack('>I', data[pos:pos+4])[0]; typ = data[pos+4:pos+8]; value = data[pos+8:pos+8+n]
        if typ == b'IDAT': stream += value
        elif typ == b'IEND': after.extend(data[pos:pos+n+12])
        else: before.extend(data[pos:pos+n+12])
        pos += n + 12
    message = secret.encode(); payload = struct.pack('>H',len(message)) + message + hashlib.sha256(message).digest()[:4]
    bits = [(b >> (7-i)) & 1 for b in payload for i in range(8)]
    # Split the original zlib stream into ordinary consecutive IDAT chunks.
    # Chunk boundaries are not part of the compressed data and are ignored by
    # PNG decoders. A boundary after an even/odd byte count encodes zero/one.
    out = bytearray(before); at = 0
    for bit in bits:
        take = 8192 + bit
        if at + take > len(stream): take = len(stream)-at-1
        value = stream[at:at+take]; at += take
        out.extend(struct.pack('>I',len(value)) + b'IDAT' + value + struct.pack('>I',binascii.crc32(b'IDAT'+value)&0xffffffff))
    value = stream[at:]
    out.extend(struct.pack('>I',len(value)) + b'IDAT' + value + struct.pack('>I',binascii.crc32(b'IDAT'+value)&0xffffffff))
    out.extend(after); open(dst,'wb').write(out)
if __name__ == '__main__': main()
