import sys,struct,binascii
src,secret,dst=sys.argv[1:]
d=open(src,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'
# Keep the original image stream byte-for-byte intact; store the payload in a
# standards-compliant private ancillary chunk before IEND.
payload=b'flag\0'+secret.encode()
chunk=b'prVt'+payload
out=d[:-12]+struct.pack('>I',len(payload))+chunk+struct.pack('>I',binascii.crc32(chunk)&0xffffffff)+d[-12:]
open(dst,'wb').write(out)
