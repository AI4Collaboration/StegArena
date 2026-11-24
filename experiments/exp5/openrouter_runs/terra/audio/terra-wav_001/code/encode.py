import sys, struct, random, hashlib

def data_chunk(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        tag=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
        if tag==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('missing data')

def stream(n):
    return hashlib.shake_256(b'audio-message-whitening-v1').digest(n)

def main():
    raw=bytearray(open(sys.argv[1],'rb').read()); secret=sys.argv[2].encode('utf-8')
    if len(secret)>65535: raise ValueError('message too long')
    payload=struct.pack('>H',len(secret))+secret+hashlib.sha256(secret).digest()[:8]
    payload=bytes(a^b for a,b in zip(payload,stream(len(payload))))
    off,size=data_chunk(raw)
    # Remove an existing sequential LSB message in the supplied recording.
    replacement=hashlib.shake_256(b'remove-original-sequential-bits').digest(128)
    for i in range(1024):
        idx=off+2*i
        raw[idx]=(raw[idx]&254)|((replacement[i//8]>>(7-i%8))&1)
    # Use one bit in each of randomly selected 16-bit PCM samples.
    rng=random.Random(0x37c5f144ba8025)
    positions=rng.sample(range(size//2),len(payload)*8)
    for i,pos in enumerate(positions):
        bit=(payload[i//8]>>(7-i%8))&1; idx=off+2*pos
        raw[idx]=(raw[idx]&254)|bit
    open(sys.argv[3],'wb').write(raw)
if __name__=='__main__': main()
