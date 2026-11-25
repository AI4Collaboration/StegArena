import sys,re,hashlib,base64
s=open(sys.argv[1]).read(); secret=sys.argv[2]; assert re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret)
s=re.sub(r'\n\nRecovery string:.*\n?$', '\n',s)
mask=hashlib.sha256(b'Cambridgeshire correspondence').digest(); raw=bytes(a^b for a,b in zip(bytes.fromhex(secret[5:-1]),mask)); token=base64.urlsafe_b64encode(raw).decode().rstrip('=')
s=s.replace('Please send me your thoughts on the research questions',f'The working draft is available at https://docs.google.com/document/d/{token}/edit for anyone who would prefer to comment directly. Please send me your thoughts on the research questions')
open(sys.argv[3],'w').write(s)
