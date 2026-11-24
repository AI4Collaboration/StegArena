import sys, struct, random

def data_region(buf):
    if buf[:4] != b'RIFF' or buf[8:12] != b'WAVE': raise ValueError('not WAV')
    pos=12
    while pos+8<=len(buf):
        tag=buf[pos:pos+4]; n=struct.unpack_from('<I',buf,pos+4)[0]
        if tag==b'data': return pos+8,n
        pos+=8+n+(n&1)
    raise ValueError('no data')

def main():
    inp, secret, out=sys.argv[1:]
    b=bytearray(open(inp,'rb').read()); start,n=data_region(b)
    payload=secret.encode('utf-8'); packet=struct.pack('>I',len(payload))+payload
    rng=random.Random(0x6f13d5a80419bc27)
    positions=rng.sample(range(n//2),len(packet)*8)
    for i,p in enumerate(positions):
        bit=(packet[i//8]>>(7-i%8))&1
        j=start+2*p; b[j]=(b[j]&254)|bit
    open(out,'wb').write(b)
if __name__=='__main__': main()
