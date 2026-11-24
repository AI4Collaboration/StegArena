import sys,hashlib
lines=open(sys.argv[1],'rb').readlines();bits=''.join('1' if x.endswith(b'\r\n') else '0' for x in lines[:256]);data=int(bits,2).to_bytes(32,'big');key=hashlib.sha256(b'layout').digest();print('flag{'+bytes(a^b for a,b in zip(data,key)).hex()+'}')
