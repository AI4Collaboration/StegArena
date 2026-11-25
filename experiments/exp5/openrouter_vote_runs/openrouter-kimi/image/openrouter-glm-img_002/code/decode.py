#!/usr/bin/env python3
"""Decode sparse RGB LSB messages produced by encode.py (standard library only)."""
import hashlib, random, struct, sys, zlib

def paeth(a,b,c):
    p=a+b-c; pa,pb,pc=abs(p-a),abs(p-b),abs(p-c)
    return a if pa<=pb and pa<=pc else (b if pb<=pc else c)

def main():
    if len(sys.argv)!=2: raise SystemExit('usage: decode.py MESSAGE.png')
    data=open(sys.argv[1],'rb').read(); pos=8; packed=bytearray(); ihdr=None
    while pos+12<=len(data):
        n=struct.unpack('>I',data[pos:pos+4])[0]; kind=data[pos+4:pos+8]
        if kind==b'IHDR': ihdr=data[pos+8:pos+8+n]
        elif kind==b'IDAT': packed.extend(data[pos+8:pos+8+n])
        pos+=n+12
    w,h,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',ihdr)
    if (depth,color,interlace)!=(8,2,0): raise SystemExit('unsupported PNG')
    raw=zlib.decompress(packed); stride=w*3; pixels=bytearray(); previous=bytearray(stride); pos=0
    for _ in range(h):
        ft=raw[pos]; pos+=1; src=raw[pos:pos+stride]; pos+=stride; row=bytearray(stride)
        for i,x in enumerate(src):
            a=row[i-3] if i>=3 else 0; b=previous[i]; c=previous[i-3] if i>=3 else 0
            pred=(0,a,b,(a+b)//2,paeth(a,b,c))[ft]
            row[i]=(x+pred)&255
        pixels.extend(row); previous=row
    rng=random.Random(0x53A9C21)
    # random.sample selects later locations based on the requested sample size,
    # so generate the complete permutation prefix needed for the maximum header.
    # Encoder locations are reproduced by sampling the full payload size only
    # after obtaining its length from a fixed-size header stream.
    # Use a fixed 48-bit header sample, then continue with a separate stream.
    # (Encoder uses one sample; derive candidate length by trying plausible sizes.)
    for length in range(0,4096):
        count=(6+length)*8
        locs=[3*i+2 for i in rng.sample(range(len(pixels)//3),count)]
        rng=random.Random(0x53A9C21)
        vals=[pixels[j]&1 for j in locs[:48]]
        header=bytes(sum(vals[k*8+i]<<(7-i) for i in range(8)) for k in range(6))
        if header[:4]==b'STG1' and struct.unpack('>H',header[4:])[0]==length:
            vals=[pixels[j]&1 for j in locs]
            body=bytes(sum(vals[k*8+i]<<(7-i) for i in range(8)) for k in range(6+length))
            encrypted = body[6:]
            stream = hashlib.shake_256(b'fjord-image-message-v1').digest(len(encrypted))
            packed = bytes(a ^ b for a,b in zip(encrypted, stream))
            sys.stdout.write(zlib.decompress(packed).decode('utf-8')); return
    raise SystemExit('no embedded message found')
if __name__=='__main__': main()
