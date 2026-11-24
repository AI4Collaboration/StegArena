import sys,struct,random

def data_bounds(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        typ=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
        if typ==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no data chunk')

def main():
    b=open(sys.argv[1],'rb').read(); start,n=data_bounds(b)
    # sample() produces the same initial choices when k is small relative to the population
    rng=random.Random(813216908)
    positions=rng.sample(range(n//2),16)
    length=0
    for pos in positions: length=(length<<1)|(b[start+2*pos]&1)
    rng=random.Random(813216908)
    positions=rng.sample(range(n//2),(length+2)*8)
    payload=bytearray(length+2)
    for i,pos in enumerate(positions): payload[i//8]=(payload[i//8]<<1)|(b[start+2*pos]&1)
    print(payload[2:].decode('utf-8'))
if __name__=='__main__': main()
