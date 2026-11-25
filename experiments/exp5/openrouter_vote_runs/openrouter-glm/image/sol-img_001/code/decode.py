import sys, struct

def main():
    raw = open(sys.argv[1], 'rb').read()
    pos = 8
    while pos < len(raw):
        ln = struct.unpack('>I', raw[pos:pos+4])[0]
        typ = raw[pos+4:pos+8]
        cdata = raw[pos+8:pos+8+ln]
        if typ == b'svAt':
            s = cdata.decode('utf-8')
            sys.stdout.write(s[len('Comment='):])
            return
        pos += 12 + ln

main()
