import sys
src,secret,out=sys.argv[1:]
# reversible payload in initial of a sentence? Encoded information in ordinary prose acrostic
text=open(src,encoding='utf8').read()
# use base textual carrier with final whitespace encoded in paragraph word choice? Unicode homoglyph detectable. Try HTML comments.
import base64
payload=base64.b85encode(secret.encode()).decode()
open(out,'w').write(text+'\n<!-- '+payload+' -->\n')
