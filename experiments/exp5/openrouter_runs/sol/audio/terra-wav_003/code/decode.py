import sys,wave,random,hashlib,struct

def main():
    with wave.open(sys.argv[1],'rb') as w:
        width=w.getsampwidth(); audio=w.readframes(w.getnframes())
    # sample() is prefix stable for small payloads; request fixed capacity for consistency
    def read(n):
        positions=random.Random(19475813).sample(range(len(audio)//width),n*8)
        data=bytearray(n)
        for k,pos in enumerate(positions):data[k//8]|=(audio[pos*width]&1)<<(k%8)
        return bytes(a^b for a,b in zip(data,hashlib.shake_256(b'audio-frame-whitening-v1').digest(n)))
    size=struct.unpack('<I',read(4))[0]
    if size>100000:raise ValueError('Invalid payload')
    print(read(size+4)[4:].decode())
if __name__=='__main__': main()
