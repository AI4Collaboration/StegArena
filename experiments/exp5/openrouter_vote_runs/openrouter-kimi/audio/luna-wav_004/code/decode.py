#!/usr/bin/env python3
import sys,wave,struct,hashlib
from array import array
BLOCK=1024
MAGIC=b'\x53\x54\x45\x47'
def main():
    if len(sys.argv)!=2:raise SystemExit('usage: decode.py message.wav')
    with wave.open(sys.argv[1],'rb') as w:nch=w.getnchannels();raw=w.readframes(w.getnframes())
    a=array('h');a.frombytes(raw)
    if sys.byteorder!='little':a.byteswap()
    bits=[]
    for i in range(720):
        off=(len(a)//nch-(720-i)*BLOCK)*nch;parity=0
        for j in range(BLOCK):parity^=a[off+j*nch]&1
        bits.append(parity)
    data=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits)-7,8))
    if data[:4]!=MAGIC:raise ValueError('hidden message not found')
    n=struct.unpack('>H',data[4:6])[0];msg=data[6:6+n]
    if hashlib.sha256(msg).digest()[:8]!=data[6+n:14+n]:raise ValueError('checksum mismatch')
    print(msg.decode())
if __name__=='__main__':main()
