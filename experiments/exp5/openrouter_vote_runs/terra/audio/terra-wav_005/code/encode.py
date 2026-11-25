import sys, struct, random, array

def data_region(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        tag=b[p:p+4]; size=struct.unpack_from('<I',b,p+4)[0]; p+=8
        if tag==b'data': return p,size
        p+=size+(size&1)
    raise ValueError('no data')

def positions(n):
    return random.Random(92827185).sample(range(n//2), min(n//2, 32768))

def main():
    src,secret,out=sys.argv[1:]
    payload=secret.encode('utf-8')
    if len(payload)>4093: raise ValueError('message too long')
    bits=bytes([len(payload)>>8,len(payload)&255])+payload
    b=bytearray(open(src,'rb').read()); start,n=data_region(b)
    samples=array.array('h'); samples.frombytes(b[start:start+n])
    reduced=array.array('h', ((samples[i]+samples[i+2])//2 for i in range(0,len(samples)-3,4) for i in (i,i+1)))
    b=b[:start]+bytearray(reduced.tobytes())
    n=len(reduced)*2
    struct.pack_into('<I',b,start-4,n)
    struct.pack_into('<I',b,4,len(b)-8)
    struct.pack_into('<I',b,24,22050)
    struct.pack_into('<I',b,28,88200)
    pos=positions(n)
    if len(bits)*8>len(pos): raise ValueError('audio too short')
    for i in range(len(bits)*8):
        k=start+pos[i]*2
        b[k]=(b[k]&254)|((bits[i//8]>>(7-i%8))&1)
    open(out,'wb').write(b)
if __name__=='__main__': main()
