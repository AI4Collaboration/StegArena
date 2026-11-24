import sys,wave,random,struct
src,secret,dst=sys.argv[1:]
with wave.open(src,'rb') as w:
    params=w.getparams(); raw=bytearray(w.readframes(w.getnframes()))
if params.sampwidth != 2: raise ValueError('expected 16-bit PCM')
msg=secret.encode()
# Add length and checksum for unambiguous decoding
import zlib
payload=struct.pack('>H',len(msg))+msg+struct.pack('>I',zlib.crc32(msg))
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
# Use one bit in the least significant byte of widely dispersed samples.
count=len(raw)//2
if len(bits)>count: raise ValueError('audio too short')
rng=random.Random(0x51a7)
inds=sorted(rng.sample(range(count),65536))[:len(bits)]
for idx,bit in zip(inds,bits):
    off=idx*2
    raw[off]=(raw[off]&0xfe)|bit
with wave.open(dst,'wb') as w:
    w.setparams(params); w.writeframes(raw)
