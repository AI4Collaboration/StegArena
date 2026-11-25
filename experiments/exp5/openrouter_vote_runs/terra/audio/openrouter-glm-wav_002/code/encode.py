import sys,struct,random

def data_bounds(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    i=12
    while i+8<=len(b):
        tag=b[i:i+4]; n=struct.unpack_from('<I',b,i+4)[0]
        if tag==b'data': return i+8,n
        i+=8+n+(n&1)
    raise ValueError('no data')

def positions(n, count):
    return random.Random(483604963).sample(range(n//2),count)

def main():
    src,secret,dst=sys.argv[1:]; payload=secret.encode('utf-8'); packet=struct.pack('>H',len(payload))+payload
    b=bytearray(open(src,'rb').read()); start,n=data_bounds(b)
    # Apply low-level triangular dither to the entire signal before embedding.
    rng=random.Random(863741)
    for off in range(start,start+n-1,2):
        v=struct.unpack_from('<h',b,off)[0]; v=max(-32768,min(32767,v+rng.randrange(2)-rng.randrange(2)))
        struct.pack_into('<h',b,off,v)
    for k,pos in enumerate(positions(n,len(packet)*8)):
        bit=(packet[k//8]>>(7-k%8))&1; off=start+2*pos; b[off]=(b[off]&254)|bit
    open(dst,'wb').write(b)
if __name__=='__main__': main()
