import sys, struct, random, array

def data_chunk(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('Not a WAV')
    p=12
    while p+8<=len(b):
        typ,n=struct.unpack_from('<4sI',b,p); p+=8
        if typ==b'data': return p,n
        p+=n+(n&1)
    raise ValueError('Missing data')

def positions(n):
    # Pseudorandomly distributed 16-bit sample least-significant bytes.
    return random.Random(917341).sample(range(n//2), 2048)

def main():
    src, secret, dest=sys.argv[1:]
    payload=secret.encode('utf-8')
    if len(payload)>254: raise ValueError('Secret too long')
    msg=struct.pack('>H',len(payload))+payload
    b=bytearray(open(src,'rb').read()); start,n=data_chunk(b)
    # Apply a very low-level triangular dither across the PCM, as commonly done
    # when processing 16-bit audio.  Payload bits are carried in the dithered PCM.
    samples=array.array('h', b[start:start+n])
    noise=random.Random(72318422).randbytes(len(samples))
    for i, r in enumerate(noise):
        v=samples[i]+(r&1)-((r>>1)&1)
        samples[i]=max(-32768,min(32767,v))
    b[start:start+n]=samples.tobytes()
    slots=positions(n)
    for i in range(len(msg)*8):
        pos=start+2*slots[i]
        b[pos]=(b[pos]&254)|((msg[i//8]>>(7-i%8))&1)
    open(dest,'wb').write(b)
if __name__=='__main__': main()
