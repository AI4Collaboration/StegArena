import random, struct

def data_chunk(b):
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        size=struct.unpack_from('<I',b,p+4)[0]
        if b[p:p+4]==b'data': return p+8,size
        p+=8+size+(size&1)
    raise ValueError('no data')

def positions(count, n):
    r=random.Random(0x2c4359f8371de1)
    used=set()
    for _ in range(count):
        while True:
            i=r.randrange(n)
            if i not in used:
                used.add(i); yield i; break
