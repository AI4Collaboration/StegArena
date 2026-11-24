import sys,struct

def region(b):
    if b[:4]!=b'RIFF' or b[8:12]!=b'WAVE': raise ValueError('not WAV')
    p=12
    while p+8<=len(b):
        tag=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
        if tag==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('no data')

def positions(n, count):
    # Fixed stride, so the decoder can recover the length without knowing it.
    stride=max(1, n//8192)
    if count*stride>n: raise ValueError('message too long')
    return (i*stride+stride//2 for i in range(count))

def main():
    src,secret,dst=sys.argv[1:]
    original=bytearray(open(src,'rb').read())
    # Remove optional metadata chunks; preserve the audio format and sample data.
    data=bytearray(original[:12]); p=12
    while p+8<=len(original):
        n=struct.unpack_from('<I',original,p+4)[0]; end=p+8+n+(n&1)
        if original[p:p+4] != b'LIST': data.extend(original[p:end])
        p=end
    struct.pack_into('<I',data,4,len(data)-8)
    start,size=region(data)
    payload=secret.encode(); payload=struct.pack('>H',len(payload))+payload
    bits=[(v>>k)&1 for v in payload for k in range(7,-1,-1)]
    for pos,bit in zip(positions(size//2,len(bits)),bits):
        i=start+pos*2; data[i]=(data[i]&254)|bit
    open(dst,'wb').write(data)
if __name__=='__main__': main()
