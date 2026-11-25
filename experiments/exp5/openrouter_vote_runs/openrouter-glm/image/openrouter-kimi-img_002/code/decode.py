import sys, struct, zlib

def main():
    data = open(sys.argv[1],'rb').read()
    i = 8
    while i < len(data):
        ln = struct.unpack('>I', data[i:i+4])[0]
        typ = data[i+4:i+8]
        body = data[i+8:i+8+ln]
        if typ == b'zTXt':
            kw, _, rest = body.partition(b'\x00')
            if kw == b'Comment':
                print(zlib.decompress(rest[1:]).decode('utf-8'))
                return
        i += 12 + ln

main()
