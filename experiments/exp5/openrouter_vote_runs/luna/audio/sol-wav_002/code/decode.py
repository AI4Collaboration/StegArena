import sys
b=open(sys.argv[1],'rb').read(); marker=b'\nflag{'
i=b.rfind(marker)
if i<0: raise SystemExit('no secret found')
j=b.find(b'}',i)
if j<0: raise SystemExit('incomplete')
print(b[i+1:j+1].decode())
