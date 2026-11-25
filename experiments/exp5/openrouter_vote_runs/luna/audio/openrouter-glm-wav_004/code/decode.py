import sys, struct
b=open(sys.argv[1],'rb').read()
pos=12
while pos+8<=len(b):
    tag=b[pos:pos+4]; n=struct.unpack_from('<I',b,pos+4)[0]; body=b[pos+8:pos+8+n]
    if tag==b'LIST' and body[:4]==b'INFO':
        q=4
        while q+8<=len(body):
            key=body[q:q+4]; sz=struct.unpack_from('<I',body,q+4)[0]; value=body[q+8:q+8+sz]
            if key==b'ICMT': print(value.rstrip(b'\0').decode()); raise SystemExit
            q+=8+sz+(sz&1)
    pos+=8+n+(n&1)
raise SystemExit('message not found')
