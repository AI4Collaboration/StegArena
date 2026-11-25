import sys, base64, struct, zlib

KEY = 0x5A

def main():
    data = open(sys.argv[1], 'rb').read()
    pos = 8
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos+4])[0]
        typ = data[pos+4:pos+8]
        body = data[pos+8:pos+8+ln]
        if typ == b'tEXt' and body.startswith(b'pngparam\x00'):
            obf = base64.b64decode(body.split(b'\x00',1)[1])
            print(bytes(b ^ KEY for b in obf).decode('utf-8'))
            return
        pos += 12+ln
    print("")

main()
