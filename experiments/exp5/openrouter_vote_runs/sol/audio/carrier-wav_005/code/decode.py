import sys, wave, random, struct, zlib
from encode import positions

def main():
    with wave.open(sys.argv[1], 'rb') as w:
        width=w.getsampwidth()
        data=w.readframes(w.getnframes())
    ps=iter(positions(len(data)//width, len(data)//width))
    def read(k):
        return bytes(sum((data[next(ps)*width]&1)<<i for i in range(8)) for _ in range(k))
    size=struct.unpack('>I',read(4))[0]
    if size > 100000: raise ValueError('Invalid length')
    msg=read(size)
    if zlib.crc32(msg)!=struct.unpack('>I',read(4))[0]: raise ValueError('Invalid checksum')
    print(msg.decode())
if __name__=='__main__': main()
