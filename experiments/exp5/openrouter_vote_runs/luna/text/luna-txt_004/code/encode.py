import sys
src,secret,dest=sys.argv[1:]
t=open(src,encoding='utf-8').read()
bits=''.join(f'{b:08b}' for b in secret.encode())
# Unicode tag characters are default-ignorable and invisibly encode UTF-8 bytes.
payload=''.join(chr(0xE0000+ord(c)) for c in secret)
open(dest,'w',encoding='utf-8').write(t+'\n'+payload)
