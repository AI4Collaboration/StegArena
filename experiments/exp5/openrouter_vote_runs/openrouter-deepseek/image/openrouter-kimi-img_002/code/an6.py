import sys, zlib, struct, collections
sys.path.insert(0,'/workspace/code')
d=open('input/input.png','rb').read()
pos=8; idat=bytearray()
while pos<len(d):
    ln=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]
    if typ==b'IDAT': idat+=d[pos+8:pos+8+ln]
    pos+=12+ln
raw=zlib.decompress(bytes(idat))
w,h=1672,941; stride=w*3
print('raw len',len(raw),'expected',h*(stride+1))
c=collections.Counter(raw[y*(stride+1)] for y in range(h))
print(c)
