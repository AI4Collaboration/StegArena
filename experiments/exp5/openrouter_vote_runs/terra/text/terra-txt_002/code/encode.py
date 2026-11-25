import sys,re,hashlib
src,secret,out=sys.argv[1:]; s=open(src,encoding='utf8').read(); m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',secret)
if not m: raise ValueError('Expected flag with 64 hexadecimal digits')
b=bytes.fromhex(m.group(1)); key=hashlib.sha256(b'Archiv Pruefung').digest(); h=bytes(a^c for a,c in zip(b,key)).hex(); s,n=re.subn(r'(?<=Audiodatei dienen: )[0-9a-f]{64}',h,s); assert n==1
open(out,'w',encoding='utf8').write(s)
