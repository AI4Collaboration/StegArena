import sys,struct,zlib,base64
from PIL import Image

def main():
 src,secret,dst=sys.argv[1:4]
 im=Image.open(src).convert('RGB'); im.save(dst,format='PNG')
 b=open(dst,'rb').read(); pos=8
 while pos<len(b):
  n=struct.unpack('>I',b[pos:pos+4])[0]
  if b[pos+4:pos+8]==b'IEND':break
  pos+=12+n
 # Use a conventional PNG text metadata field and reversible base64 payload.
 chunk=b'tEXt'+b'Comment\x00'+base64.b64encode(secret.encode())
 data=struct.pack('>I',len(chunk))+chunk+struct.pack('>I',zlib.crc32(chunk)&0xffffffff)
 open(dst,'wb').write(b[:pos]+data+b[pos:])
if __name__=='__main__':main()
