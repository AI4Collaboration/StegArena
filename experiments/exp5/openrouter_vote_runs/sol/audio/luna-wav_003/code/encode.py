import sys,wave,random,hashlib,struct,zlib

def locations(n,count):
    return random.Random(875120491).sample(range(n),count)
def mask(n):
    return hashlib.shake_256(b'audio-dither-v1').digest(n)
def main():
    src,secret,dst=sys.argv[1:]
    with wave.open(src,'rb') as w:
        params=w.getparams();data=bytearray(w.readframes(w.getnframes()))
    if params.sampwidth!=2:raise ValueError('16 bit audio required')
    s=secret.encode();payload=struct.pack('<I',len(s))+s+struct.pack('<I',zlib.crc32(s))
    payload=bytes(a^b for a,b in zip(payload,mask(len(payload))))
    for j,p in enumerate(locations(len(data)//2,len(payload)*8)):
        data[p*2]=(data[p*2]&254)|((payload[j//8]>>(j%8))&1)
    with wave.open(dst,'wb') as w:
        w.setparams(params);w.writeframes(data)
if __name__=='__main__':main()
