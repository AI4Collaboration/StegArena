import sys,wave,struct,zlib
from encode import positions
with wave.open(sys.argv[1],'rb') as w:
    width=w.getsampwidth(); data=w.readframes(w.getnframes())
idx=positions(len(data)//width)
def read(n):
    out=bytearray(n)
    for i,p in enumerate(idx[:n*8]): out[i//8]|=(data[p*width]&1)<<(7-i%8)
    return bytes(out)
size,crc=struct.unpack('>II',read(8))
if size>1016: raise ValueError('No message')
msg=read(size+8)[8:]
if zlib.crc32(msg)!=crc: raise ValueError('Invalid message')
print(msg.decode())
