import sys,struct,random,hashlib,os,array

def data_chunk(buf):
    if buf[:4] != b'RIFF' or buf[8:12] != b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8 <= len(buf):
        name=buf[p:p+4]; size=struct.unpack_from('<I',buf,p+4)[0]
        if name==b'data': return p+8,size
        p+=8+size+(size&1)
    raise ValueError('no data chunk')

def main():
    src,secret,dst=sys.argv[1:]
    b=bytearray(open(src,'rb').read()); start,size=data_chunk(b)
    msg=secret.encode(); payload=len(msg).to_bytes(2,'big')+msg
    mask=hashlib.shake_256(b'wave-channel-mask-v2').digest(len(payload))
    payload=bytes(a^c for a,c in zip(payload,mask))
    rng=random.Random(53465993091); direction=random.Random(6451038831)
    # Set the parity of the sum of each independently chosen group; changing
    # just one sample by one level preserves the rest of the signal.
    for i in range(len(payload)*8):
        bit=(payload[i//8]>>(7-i%8))&1
        first=rng.randrange(size//2-128)
        parity=0
        for j in range(128): parity^=b[start+2*(first+j)]&1
        if parity!=bit:
            off=start+2*(first+direction.randrange(128))
            value=struct.unpack_from('<h',b,off)[0]
            d=1 if direction.randrange(2) else -1
            if value==32767: d=-1
            if value==-32768: d=1
            struct.pack_into('<h',b,off,value+d)
    open(dst,'wb').write(b)
if __name__=='__main__': main()
