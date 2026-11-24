import sys, random, struct

def data_chunk(b):
    if b[:4] != b'RIFF' or b[8:12] != b'WAVE': raise ValueError('Not a RIFF WAVE')
    p=12
    while p+8 <= len(b):
        tag=b[p:p+4]; size=struct.unpack_from('<I',b,p+4)[0]
        if tag == b'data': return p+8, min(size,len(b)-p-8)
        p += 8+size+(size&1)
    raise ValueError('No data chunk')

def positions(n):
    r=random.Random(0x24a58efc1918)
    used=set()
    while True:
        i=r.randrange(n)
        if i not in used:
            used.add(i); yield i

def main():
    source, secret, dest=sys.argv[1:]
    original=open(source,'rb').read()
    b=bytearray(original[:12]); p=12
    while p+8<=len(original):
        size=struct.unpack_from('<I',original,p+4)[0]
        end=p+8+size+(size&1)
        if end>len(original): raise ValueError('Malformed WAV')
        if original[p:p+4] != b'LIST': b.extend(original[p:end])
        p=end
    struct.pack_into('<I',b,4,len(b)-8)
    start,size=data_chunk(b)
    payload=secret.encode('utf-8')
    if len(payload)>65535 or (len(payload)+2)*8>size//2: raise ValueError('Message too large')
    payload=struct.pack('>H',len(payload))+payload
    pos=positions(size//2)
    for byte in payload:
        for shift in range(7,-1,-1):
            j=start+2*next(pos)
            b[j]=(b[j]&254)|((byte>>shift)&1)
    open(dest,'wb').write(b)
if __name__=='__main__': main()
