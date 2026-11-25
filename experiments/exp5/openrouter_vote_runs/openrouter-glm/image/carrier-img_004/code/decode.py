import sys, struct

def main():
    raw = open(sys.argv[1], 'rb').read()
    pos = 0
    while pos < len(raw):
        if raw[pos:pos+4] == b'ztEg':
            ln = struct.unpack('>I', raw[pos-4:pos])[0]
            data = raw[pos+4:pos+4+ln]
            print(data.split(b'\x00', 1)[1].decode('utf-8'))
            return
        pos += 1
    raise SystemExit('not found')

main()
