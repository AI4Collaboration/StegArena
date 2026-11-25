import sys, random, struct, zlib

def data_range(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        tag=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
        if tag==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no data')

def main():
    src,secret,dst=sys.argv[1:]; b=bytearray(open(src,'rb').read()); start,size=data_range(b)
    try:
        if not secret.startswith('flag{') or not secret.endswith('}'): raise ValueError()
        msg=bytes.fromhex(secret[5:-1]); mode=1
    except ValueError: msg=secret.encode(); mode=0
    if len(msg)>65535: raise ValueError('too long')
    payload=bytes([mode])+struct.pack('>H',len(msg))+msg+struct.pack('>I',zlib.crc32(msg))
    rng=random.Random(0x472514ad927); used=set()
    for byte in payload:
        for i in range(7,-1,-1):
            idx=rng.randrange(size//2)
            while idx in used: idx=rng.randrange(size//2)
            used.add(idx); p=start+idx*2; b[p]=(b[p]&254)|((byte>>i)&1)
    open(dst,'wb').write(b)
if __name__=='__main__': main()
