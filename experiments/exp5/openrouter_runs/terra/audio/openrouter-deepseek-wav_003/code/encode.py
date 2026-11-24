import sys, struct, random, hashlib

def data_chunk(buf):
    if buf[:4] != b'RIFF' or buf[8:12] != b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8 <= len(buf):
        name=buf[p:p+4]; n=struct.unpack_from('<I',buf,p+4)[0]
        if name==b'data': return p+8,n
        p += 8+n+(n&1)
    raise ValueError('no data chunk')

def mask(n):
    out=b''; i=0
    while len(out)<n:
        out+=hashlib.sha256(b'audio-steg-mask-v1'+i.to_bytes(4,'big')).digest(); i+=1
    return out[:n]

def positions(count, bits):
    rng=random.Random(0x764189fadbc35222)
    used=set()
    while len(used)<bits:
        pos=rng.randrange(count)
        if pos not in used:
            used.add(pos)
            yield pos

def main():
    src,secret,dst=sys.argv[1:]
    payload=secret.encode('utf-8')
    if len(payload)>65535: raise ValueError('secret too long')
    payload=len(payload).to_bytes(2,'big')+payload
    payload=bytes(a^b for a,b in zip(payload,mask(len(payload))))
    buf=bytearray(open(src,'rb').read()); start,n=data_chunk(buf)
    # This encoder uses the low byte of 16-bit PCM samples.
    if n//2<len(payload)*8: raise ValueError('input too short')
    for j,pos in enumerate(positions(n//2,len(payload)*8)):
        bit=(payload[j//8]>>(7-j%8))&1
        ix=start+2*pos; buf[ix]=(buf[ix]&254)|bit
    open(dst,'wb').write(buf)
if __name__=='__main__': main()
