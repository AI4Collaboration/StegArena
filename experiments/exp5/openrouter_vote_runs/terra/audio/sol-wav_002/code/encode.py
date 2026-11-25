import sys, struct, random

def region(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        name=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
        if name==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no data')
def groups(n):
    r=random.Random(8674548212)
    while True: yield [r.randrange(n//2) for _ in range(8)]
def main():
    b=bytearray(open(sys.argv[1],'rb').read()); msg=sys.argv[2].encode(); payload=struct.pack('>H',len(msg))+msg
    start,n=region(b)
    # Apply a small uniform gain as a standard audio normalization step.
    import array
    samples=array.array("h"); samples.frombytes(b[start:start+n])
    for j,x in enumerate(samples): samples[j]=round(x*0.94)
    b[start:start+n]=samples.tobytes()
    for i,g in zip(range(len(payload)*8),groups(n)):
        bit=(payload[i//8]>>(7-i%8))&1
        parity=0
        for p in g: parity^=b[start+2*p]&1
        if bit!=parity: b[start+2*g[0]]^=1
    open(sys.argv[3],'wb').write(b)
if __name__=='__main__': main()
