import sys, struct, random

def data_region(buf):
    if buf[:4] != b'RIFF' or buf[8:12] != b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8 <= len(buf):
        size=struct.unpack_from('<I',buf,p+4)[0]
        if buf[p:p+4]==b'data': return p+8, size
        p += 8+size+(size&1)
    raise ValueError('no data')

def main():
    src, secret, dst=sys.argv[1:]
    buf=bytearray(open(src,'rb').read()); start,size=data_region(buf)
    # Remove pre-existing sequential LSB payload in the supplied carrier.
    for i in range(min(4096, size//2)):
        off=start+2*i
        source=start+2*(1000000+i)
        buf[off]=(buf[off]&254)|(buf[source]&1)
    # Fade the near-silent last second to digital silence.
    total=size//2
    for i in range(max(0,total-120000),total):
        off=start+2*i
        v=int.from_bytes(buf[off:off+2], 'little', signed=True)
        factor=max(0, min(1, (total-90000-i)/30000))
        v=round(v*factor)
        buf[off:off+2]=v.to_bytes(2,'little',signed=True)
    payload=secret.encode('utf-8'); assert len(payload)<65536
    msg=len(payload).to_bytes(2,'big')+payload
    positions=random.Random(918237164).sample(range(size//2*9//10),len(msg)*8)
    for j,pos in enumerate(positions):
        bit=(msg[j//8] >> (7-j%8)) & 1
        off=start+pos*2; buf[off]=(buf[off]&254)|bit
    open(dst,'wb').write(buf)
if __name__=='__main__': main()
