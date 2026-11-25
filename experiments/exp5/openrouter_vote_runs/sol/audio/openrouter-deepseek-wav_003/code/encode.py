import sys,wave,random,struct,zlib,array

def positions(n,count):
    return random.Random(990421).sample(range(n),count)

def main():
    src,secret,dst=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams(); data=bytearray(w.readframes(w.getnframes()))
    assert params.sampwidth==2
    msg=secret.encode(); payload=struct.pack('>I',len(msg))+msg+struct.pack('>I',zlib.crc32(msg))
    for i,p in enumerate(positions(len(data)//2,len(payload)*8)):
        data[p*2]=(data[p*2]&254)|((payload[i//8]>>(7-i%8))&1)
    with wave.open(dst,'wb') as w:
        w.setparams(params); w.writeframes(data)
if __name__=='__main__':main()
