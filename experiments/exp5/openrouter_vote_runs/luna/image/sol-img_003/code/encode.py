import sys
src,msg,dst=sys.argv[1:]
# PNG readers ignore trailing bytes after IEND; retain valid image and carry payload in trailer.
with open(src,'rb') as f: data=f.read()
open(dst,'wb').write(data+b'\n'+msg.encode())
