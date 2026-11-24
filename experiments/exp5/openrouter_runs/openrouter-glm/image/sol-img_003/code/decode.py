import sys, struct, zlib
sys.path.insert(0,'/workspace/code')
from pngio import read_png

def main():
    w,h,raw,stride,chunks = read_png(sys.argv[1])
    # re-read IDAT bytes directly
    d = open(sys.argv[1],'rb').read()
    i=8; idat=b''
    while i<len(d):
        ln=struct.unpack('>I',d[i:i+4])[0]; t=d[i+4:i+8]
        if t==b'IDAT': idat+=d[i+8:i+8+ln]
        i+=12+ln
    assert idat[:2]==b'\x78\x9c'
    s = idat[2:]
    bits=[]
    p=0
    while True:
        hdr = s[p]
        if hdr & 0x06:  # not stored
            break
        ln = struct.unpack('<H', s[p+1:p+3])[0]
        nln = struct.unpack('<H', s[p+3:p+5])[0]
        assert nln == (~ln)&0xFFFF
        bits.append(ln & 1)
        p += 5 + ln
        if ln > 1: break
    ln = int(''.join(map(str,bits[:16])),2)
    assert 16+ln*8 <= len(bits)
    data = bytes(int(''.join(map(str,bits[16+i*8:24+i*8])),2) for i in range(ln))
    print(data.decode())

main()
