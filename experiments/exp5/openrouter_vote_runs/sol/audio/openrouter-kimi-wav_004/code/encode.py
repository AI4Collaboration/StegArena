import sys,wave,random,struct,zlib

def positions(n,k):
    return random.Random(0x87AC421935E).sample(range(n),k)

def main():
    src,secret,dst=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    if params.sampwidth!=2: raise ValueError('16-bit PCM required')
    msg=secret.encode()
    payload=struct.pack('>I',len(msg))+msg+struct.pack('>I',zlib.crc32(msg))
    # Spread one-bit changes uniformly over the recording.
    for i,p in enumerate(positions(len(data)//2,len(payload)*8)):
        bit=(payload[i//8]>>(7-i%8))&1
        data[2*p]=(data[2*p]&254)|bit
    with wave.open(dst,'wb') as w:
        w.setparams(params);w.writeframes(data)
if __name__=='__main__':main()
