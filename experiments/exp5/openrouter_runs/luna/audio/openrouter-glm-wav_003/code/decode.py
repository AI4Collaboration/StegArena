import sys,struct
b=open(sys.argv[1],'rb').read()
pos=12
while pos+8<=len(b):
 tag=b[pos:pos+4]; n=struct.unpack_from('<I',b,pos+4)[0]; body=b[pos+8:pos+8+n]
 if tag==b'LIST' and body[:8]==b'INFOICMT': print(body[8:].decode().rstrip('\0'));sys.exit()
 pos+=8+n+(n&1)
sys.exit('not found')
