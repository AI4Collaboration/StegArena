import sys,wave,random,struct,zlib
with wave.open(sys.argv[1],'rb') as w:
    raw=w.readframes(w.getnframes())
count=len(raw)//2
inds=sorted(random.Random(0x51a7).sample(range(count),65536))
def unpack(nbytes):
    b=bytearray(nbytes)
    for j,idx in enumerate(inds[:nbytes*8]): b[j//8]|=(raw[idx*2]&1)<<(7-j%8)
    return bytes(b)
h=unpack(2); ln=struct.unpack('>H',h)[0]; data=unpack(ln+6)
msg=data[2:2+ln]
if zlib.crc32(msg)!=struct.unpack('>I',data[2+ln:])[0]: raise SystemExit('checksum failure')
print(msg.decode())
