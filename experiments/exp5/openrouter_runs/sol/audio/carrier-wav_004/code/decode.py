import sys,wave,struct,zlib
from encode import positions
with wave.open(sys.argv[1],'rb') as f:
    data=f.readframes(f.getnframes())
raw=bytearray(1024)
for k,pos in enumerate(positions(len(data)//2)):
    raw[k//8]|=(data[pos*2]&1)<<(k%8)
n=struct.unpack('<I',raw[:4])[0]
if n>1016: raise ValueError('invalid length')
payload=bytes(raw[4:4+n])
if zlib.crc32(payload)!=struct.unpack('<I',raw[4+n:8+n])[0]: raise ValueError('invalid checksum')
print(payload.decode('utf-8'))
