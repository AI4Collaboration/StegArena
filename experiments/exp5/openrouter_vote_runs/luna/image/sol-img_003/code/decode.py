import sys
b=open(sys.argv[1],'rb').read(); marker=b'\nflag{'
i=b.rfind(marker)
if i<0: raise SystemExit('message not found')
print(b[i+1:].decode())
