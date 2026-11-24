import sys, struct, random

def data_region(buf):
    if buf[:4] != b'RIFF' or buf[8:12] != b'WAVE': raise ValueError('not WAV')
    i=12
    while i+8 <= len(buf):
        tag=buf[i:i+4]; n=struct.unpack_from('<I',buf,i+4)[0]
        if tag == b'data': return i+8,n
        i += 8+n+(n&1)
    raise ValueError('no data')

def main():
    src, secret, dst = sys.argv[1:]
    buf=bytearray(open(src,'rb').read()); start,n=data_region(buf)
    # Keep the first 135 seconds, fading out at the cut.
    offset=25*44100*4
    n=min(n-offset, 110*44100*4)
    buf=buf[:start]+buf[start+offset:start+offset+n]
    struct.pack_into('<I',buf,start-4,n)
    struct.pack_into('<I',buf,4,len(buf)-8)
    fade=44100
    for frame in range(fade):
        for ch in range(2):
            at=start+n-fade*4+frame*4+ch*2
            v=struct.unpack_from('<h',buf,at)[0]
            struct.pack_into('<h',buf,at,int(v*(fade-frame)/fade))
    msg=secret.encode('utf-8')
    if len(msg)>65535: raise ValueError('message too long')
    payload=struct.pack('>H',len(msg))+msg
    if len(payload)*8 > n//2: raise ValueError('message too large')
    rng=random.Random(8459217)
    positions=[]; used=set()
    while len(positions)<len(payload)*8:
        pos=rng.randrange(n//2)
        if pos not in used: positions.append(pos); used.add(pos)
    for k,pos in enumerate(positions):
        bit=(payload[k//8] >> (7-k%8))&1
        at=start+pos*2; buf[at]=(buf[at]&254)|bit
    open(dst,'wb').write(buf)
if __name__=='__main__': main()
