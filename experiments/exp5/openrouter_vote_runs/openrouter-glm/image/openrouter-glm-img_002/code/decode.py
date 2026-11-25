import sys, struct
def main():
    raw = open(sys.argv[1],'rb').read()
    pos = 8
    while pos < len(raw):
        ln = struct.unpack('>I', raw[pos:pos+4])[0]
        typ = raw[pos+4:pos+8]
        data = raw[pos+8:pos+8+ln]
        if typ == b'tEXt':
            kw, _, val = data.partition(b'\x00')
            if kw == b'Raw profile type iptc':
                print(val.partition(b'\x00')[2].decode('utf-8','replace')); return
        pos += 12 + ln
main()
