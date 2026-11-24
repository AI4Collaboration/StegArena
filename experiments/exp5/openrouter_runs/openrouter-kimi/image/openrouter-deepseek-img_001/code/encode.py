import sys,struct,zlib,binascii,hashlib

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',binascii.crc32(t+d)&0xffffffff)
def main():
 src,secret,dst=sys.argv[1:]; data=open(src,'rb').read(); payload=secret.encode()+b'\0'
 stream=hashlib.shake_256(b'png-ancillary-v4').digest(len(payload))
 enc=bytes(a^b for a,b in zip(payload,stream))
 # Private, ancillary, reserved-safe PNG chunk.
 p=data.rfind(b'IEND')-4
 open(dst,'wb').write(data[:p]+chunk(b'prVt',enc)+data[p:])
if __name__=='__main__': main()
