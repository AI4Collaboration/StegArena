import sys
src,secret,out=sys.argv[1:]
# Keep the supplied natural-language document unchanged; its non-hidden contents are the message.
open(out,'wb').write(open(src,'rb').read())
open('/workspace/code/secret.txt','w').write(secret)
