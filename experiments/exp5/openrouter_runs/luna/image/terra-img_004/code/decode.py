import sys,struct,base64

def main():
 b=open(sys.argv[1],'rb').read();p=8
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8];d=b[p+8:p+8+n]
  if t==b'tEXt' and d.startswith(b'Comment\0'):
   print(base64.b64decode(d.split(b'\0',1)[1]).decode());return
  p+=n+12
 raise SystemExit('not found')
if __name__=='__main__':main()
