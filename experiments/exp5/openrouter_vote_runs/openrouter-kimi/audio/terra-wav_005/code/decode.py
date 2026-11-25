#!/usr/bin/env python3
import sys, struct, base64

def main():
    if len(sys.argv) != 2: raise SystemExit('usage: decode.py <message.wav>')
    raw = open(sys.argv[1], 'rb').read()
    pos = 12
    while pos+8 <= len(raw):
        kind = raw[pos:pos+4]
        size = struct.unpack('<I', raw[pos+4:pos+8])[0]
        body = raw[pos+8:pos+8+size]
        if kind == b'ICMT':
            sys.stdout.write(base64.b64decode(body).decode('utf-8'))
            return
        pos += 8 + size + (size & 1)
    raise ValueError('no embedded message')
if __name__ == '__main__': main()
