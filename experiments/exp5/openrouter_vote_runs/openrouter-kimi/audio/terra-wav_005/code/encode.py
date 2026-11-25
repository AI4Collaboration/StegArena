#!/usr/bin/env python3
import sys, struct, base64

def main():
    if len(sys.argv) != 4: raise SystemExit('usage: encode.py <input.wav> <secret> <output.wav>')
    src, secret, dst = sys.argv[1:]
    raw = open(src, 'rb').read()
    if raw[:4] != b'RIFF' or raw[8:12] != b'WAVE': raise ValueError('RIFF WAV required')
    payload = base64.b64encode(secret.encode('utf-8'))
    body = b'ICMT' + struct.pack('<I', len(payload)) + payload
    if len(payload) & 1: body += b'\0'
    out = raw + body
    out = out[:4] + struct.pack('<I', len(out)-8) + out[8:]
    open(dst, 'wb').write(out)
if __name__ == '__main__': main()
