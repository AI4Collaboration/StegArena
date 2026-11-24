#!/usr/bin/env python3
import sys,wave,array,random,struct,zlib,hashlib

def crypt(data):
    out=bytearray()
    for i in range((len(data)+31)//32):out.extend(hashlib.sha256(b'audio-message-key-7f31'+struct.pack('>I',i)).digest())
    return bytes(a^b for a,b in zip(data,out))
with wave.open(sys.argv[1],'rb') as w:
    raw=w.readframes(w.getnframes())
s=array.array('h');s.frombytes(raw)
if sys.byteorder!='little':s.byteswap()
# Two-byte length, up to 1024 bytes of message, and four-byte checksum.
rng=random.Random(0x6a913f27)
positions=rng.sample(range(len(s)),(2+1024+4)*8)
def getbytes(n,offset=0):
    out=bytearray()
    for j in range(n):
        v=0
        for k in range(8):v=(v<<1)|(s[positions[(offset+j)*8+k]]&1)
        out.append(v)
    return bytes(out)
head=crypt(getbytes(2));n=struct.unpack('>H',head)[0]
if n>1024:raise ValueError('invalid message length')
plain=crypt(getbytes(n+6));msg=plain[2:2+n];crc=struct.unpack('>I',plain[2+n:6+n])[0]
if zlib.crc32(msg)!=crc:raise ValueError('integrity check failed')
print(msg.decode())
