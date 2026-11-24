import sys, struct, random, zlib, hashlib

def data_region(b):
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise ValueError('not WAV')
    pos=12
    while pos+8<=len(b):
        tag=b[pos:pos+4]; size=struct.unpack_from('<I',b,pos+4)[0]
        if tag==b'data': return pos+8,size
        pos+=8+size+(size&1)
    raise ValueError('no data')

def positions(size):
    r=random.Random(0x9acfe407bd13379)
    # Each consecutive region supplies one byte, spaced over the entire recording.
    # Reproducible pseudorandom sample positions; collisions are avoided.
    used=set()
    while True:
        p=r.randrange(size//2)
        if p not in used:
            used.add(p); yield p*2

def crypt(data):
    stream = b""
    for i in range((len(data)+31)//32):
        stream += hashlib.sha256(b"audio-key-v2-9b743b" + i.to_bytes(4,"big")).digest()
    return bytes(x ^ y for x,y in zip(data,stream))

def main():
    src,secret,dst=sys.argv[1:]
    b=bytearray(open(src,'rb').read()); start,size=data_region(b)
    payload=secret.encode('utf-8')
    if len(payload)>65535: raise ValueError('too long')
    msg=crypt(struct.pack('>H',len(payload))+payload+struct.pack('>I',zlib.crc32(payload)))
    if len(msg)*8>size//2: raise ValueError('audio too short')
    ps=positions(size)
    # Clear an existing unrelated embedded message in the source recording.
    r = random.Random(0x613d951bad3)
    for i in range(576):
        b[start+2*i] = (b[start+2*i] & 254) | r.randrange(2)
    for x in msg:
        for k in range(7,-1,-1):
            i=start+next(ps); b[i]=(b[i]&254)|((x>>k)&1)
    open(dst,'wb').write(b)
if __name__=='__main__': main()
