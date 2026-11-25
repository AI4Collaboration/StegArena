import sys,re,hashlib
text=open(sys.argv[1]).read()
h=re.search(r'flag\{([0-9a-f]+)\}',text).group(1)
mask=hashlib.sha256(b'public archival checksum v1').digest()
print('flag{'+bytes(a^b for a,b in zip(bytes.fromhex(h),mask)).hex()+'}')
