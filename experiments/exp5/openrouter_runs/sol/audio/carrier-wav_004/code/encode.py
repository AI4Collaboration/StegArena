import sys,wave,random,struct,zlib

def positions(n):
    return random.Random(0x93715A).sample(range(n),8192)

def main():
    src,secret,dst=sys.argv[1:]
    payload=secret.encode('utf-8')
    packet=struct.pack('<I',len(payload))+payload+struct.pack('<I',zlib.crc32(payload))
    with wave.open(src,'rb') as f:
        params=f.getparams(); data=bytearray(f.readframes(f.getnframes()))
    if params.sampwidth!=2: raise ValueError('16-bit PCM required')
    if len(packet)*8>8192: raise ValueError('payload too long')
    for k,pos in enumerate(positions(len(data)//2)[:len(packet)*8]):
        idx=pos*2
        data[idx]=(data[idx]&254)|((packet[k//8]>>(k%8))&1)
    with wave.open(dst,'wb') as f:
        f.setparams(params); f.writeframes(data)
if __name__=='__main__': main()
