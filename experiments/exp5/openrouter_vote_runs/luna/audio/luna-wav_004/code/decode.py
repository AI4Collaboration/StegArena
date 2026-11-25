import sys,struct
b=open(sys.argv[1],'rb').read(); i=b.find(b'JUNK'); n=struct.unpack_from('<I',b,i+4)[0]; print(b[i+8:i+8+n].decode())
