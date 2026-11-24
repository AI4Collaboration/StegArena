import sys, struct

def main():
    data = open(sys.argv[1], 'rb').read()
    # walk RIFF chunks
    pos = 12
    while pos + 8 <= len(data):
        cid = data[pos:pos+4]
        size = struct.unpack('<I', data[pos+4:pos+8])[0]
        body = data[pos+8:pos+8+size]
        if cid == b'LIST' and body[:4] == b'INFO':
            p = 4
            while p + 8 <= len(body):
                sid = body[p:p+4]
                sz = struct.unpack('<I', body[p+4:p+8])[0]
                val = body[p+8:p+8+sz]
                if sid == b'ICMT':
                    print(val.rstrip(b'\x00').decode())
                    return
                p += 8 + sz + (sz & 1)
        pos += 8 + size + (size & 1)

main()
