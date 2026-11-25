import sys,struct
b=open(sys.argv[1],'rb').read()
pos=12
while pos+8<=len(b):
 tag=b[pos:pos+4]; n=int.from_bytes(b[pos+4:pos+8],'little'); data=b[pos+8:pos+8+n]
 if tag==b'LIST':
  q=0
  while q+8<=len(data):
   key=data[q:q+4]; size=int.from_bytes(data[q+4:q+8],'little'); val=data[q+8:q+8+size]
   if key==b'ICMT': print(val.rstrip(b'\0').decode(),end=''); raise SystemExit
   q+=8+size+(size&1)
 pos+=8+n+(n&1)
raise SystemExit('secret not found')
