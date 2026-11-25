import sys, wave, random

def data_info(path):
    with wave.open(path,'rb') as w:
        assert w.getsampwidth()==2
        count=w.getnframes()*w.getnchannels()
    b=bytearray(open(path,'rb').read())
    pos=12
    while pos+8<=len(b):
        size=int.from_bytes(b[pos+4:pos+8],'little')
        if b[pos:pos+4]==b'data': return b,pos+8,count
        pos+=8+size+(size&1)
    raise ValueError('no data')

def indices(count):
    return random.Random(73198513).sample(range(count), min(count, 8192))

if __name__=='__main__':
    src,secret,dst=sys.argv[1:]
    payload=secret.encode()
    if len(payload)>1022: raise ValueError('secret too long')
    data=len(payload).to_bytes(2,'big')+payload
    b,start,count=data_info(src)
    for i,idx in enumerate(indices(count)[:len(data)*8]):
        bit=(data[i//8]>>(7-i%8))&1
        off=start+2*idx
        b[off]=(b[off]&254)|bit
    open(dst,'wb').write(b)
