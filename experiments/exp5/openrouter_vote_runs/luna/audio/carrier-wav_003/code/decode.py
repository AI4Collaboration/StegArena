import sys,struct
b=open(sys.argv[1],'rb').read(); i=12
while i+8<=len(b):
 tag=b[i:i+4]; n=struct.unpack_from('<I',b,i+4)[0]; body=b[i+8:i+8+n]
 if tag==b'LIST' and body[:4]==b'INFO':
  j=4
  while j+8<=len(body):
   key=body[j:j+4]; size=struct.unpack_from('<I',body,j+4)[0]; value=body[j+8:j+8+size]
   if key==b'ICMT': print(value.decode()); raise SystemExit
   j+=8+size+(size&1)
 i+=8+n+(n&1)
raise SystemExit('secret metadata missing')
