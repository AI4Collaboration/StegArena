import sys,random,struct

def main():
    b=open(sys.argv[1],'rb').read(); p=12
    while p+8<=len(b):
        tag=b[p:p+4]; n=int.from_bytes(b[p+4:p+8],'little')
        if tag==b'data': break
        p+=8+n+(n&1)
    else: raise ValueError('No data chunk')
    start=p+8; rng=random.Random(98712345)
    # sample() produces the same prefix for these small samples.
    positions=rng.sample(range(n//2),32)
    length=0
    for pos in positions: length=(length<<1)|(b[start+2*pos]&1)
    if length>100000 or (length+4)*8>n//2: raise ValueError('invalid length')
    positions=random.Random(98712345).sample(range(n//2),(length+4)*8)
    data=bytearray(length)
    for i,pos in enumerate(positions[32:]): data[i//8]|=(b[start+2*pos]&1)<<(7-i%8)
    print(data.decode('utf-8'))
if __name__=='__main__':main()
