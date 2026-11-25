#!/usr/bin/env python3
import sys, hashlib
def main():
    text = open(sys.argv[1], encoding='utf-8').read()
    bits = ''.join(f'{len(line) - len(line.rstrip(" ")):07b}' for line in text.splitlines())
    if len(bits) < 16: raise SystemExit('no payload')
    n = int(bits[:16], 2); end = 16 + n * 8 + 32
    if len(bits) < end: raise SystemExit('truncated payload')
    data = bytes(int(bits[i:i+8], 2) for i in range(16, 16+n*8, 8))
    check = bytes(int(bits[i:i+8], 2) for i in range(16+n*8, end, 8))
    if hashlib.sha256(data).digest()[:4] != check: raise SystemExit('checksum mismatch')
    sys.stdout.write(data.decode())
if __name__ == '__main__': main()
