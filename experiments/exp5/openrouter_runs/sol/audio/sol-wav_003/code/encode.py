import sys, wave, random, struct, zlib

def positions(count):
    return random.Random(8174429).sample(range(count), 8192)

def main():
    source, secret, dest = sys.argv[1:]
    with wave.open(source,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    msg=secret.encode(); payload=struct.pack('>II',len(msg),zlib.crc32(msg))+msg
    if len(payload)*8>8192: raise ValueError('Too long')
    for i,p in enumerate(positions(len(data)//params.sampwidth)[:len(payload)*8]):
        j=p*params.sampwidth
        data[j]=(data[j]&254)|((payload[i//8]>>(7-i%8))&1)
    with wave.open(dest,'wb') as w:
        w.setparams(params); w.writeframes(data)
if __name__=='__main__': main()
