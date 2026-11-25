#!/usr/bin/env python3
import sys,hashlib

def main():
    if len(sys.argv)!=4: raise SystemExit('usage: encode.py input.wav secret output.wav')
    src,secret,dst=sys.argv[1:]
    data=secret.encode('utf-8')
    key=hashlib.sha256(b'wav ancillary data v1').digest()
    body=bytes(b^key[i%len(key)] for i,b in enumerate(data))
    raw=bytearray(open(src,'rb').read())
    # A standard RIFF LIST/INFO comment is part of the container, not its PCM.
    text=b'Archive catalogue: '+body.hex().encode()+b'\x00'
    if len(text)&1:text+=b'\x00'
    info=b'ICMT'+len(text).to_bytes(4,'little')+text
    chunk=b'LIST'+(4+len(info)).to_bytes(4,'little')+b'INFO'+info
    raw.extend(chunk);raw[4:8]=len(raw).to_bytes(4,'little')
    open(dst,'wb').write(raw)
if __name__=='__main__':main()
