import sys, struct, random

def data_chunk(b):
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise ValueError('not WAV')
    pos=12
    while pos+8 <= len(b):
        tag=b[pos:pos+4]; size=struct.unpack_from('<I',b,pos+4)[0]
        if tag == b'data': return pos+8,size
        pos+=8+size+(size&1)
    raise ValueError('no data chunk')

def positions(size,n):
    return random.Random(0x62481399aabbeeff).sample(range(size//2),n)

def main():
    src,secret,dst=sys.argv[1:]
    payload=secret.encode('utf-8')
    if len(payload)>65535: raise ValueError('secret too long')
    data=bytearray(open(src,'rb').read()); start,size=data_chunk(data)
    # Separate deterministic position streams ensure that decoding can read the length first.
    bits=''.join(f'{x:08b}' for x in struct.pack('>H',len(payload))+payload)
    # Prefix stability: generate indices without replacement, independent of payload length.
    rng=random.Random(0x62481399aabbeeff); seen=set()
    for bit in bits:
        while True:
            j=rng.randrange(size//2)
            if j not in seen: seen.add(j); break
        i=start+2*j; data[i]=(data[i]&254)|int(bit)
    open(dst,'wb').write(data)
if __name__=='__main__': main()
