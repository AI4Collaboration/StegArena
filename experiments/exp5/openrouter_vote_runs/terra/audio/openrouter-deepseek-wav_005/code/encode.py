import sys, struct, random

def data_range(buf):
    if buf[:4] != b'RIFF' or buf[8:12] != b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8 <= len(buf):
        tag=buf[p:p+4]; n=struct.unpack_from('<I',buf,p+4)[0]
        if tag==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no audio data')

def main():
    inp, secret, out = sys.argv[1:]
    b=bytearray(open(inp,'rb').read()); start,n=data_range(b)
    msg=secret.encode('utf-8'); payload=struct.pack('>I',len(msg))+msg
    if len(payload)*8>n//2: raise ValueError('too long')
    rng=random.Random(803419672773517); used=set()
    for k in range(len(payload)*8):
        pos=rng.randrange(n//2)
        while pos in used: pos=rng.randrange(n//2)
        used.add(pos)
        i=start+2*pos; bit=(payload[k//8]>>(7-k%8))&1
        b[i]=(b[i]&254)|bit
    open(out,'wb').write(b)
if __name__=='__main__': main()
