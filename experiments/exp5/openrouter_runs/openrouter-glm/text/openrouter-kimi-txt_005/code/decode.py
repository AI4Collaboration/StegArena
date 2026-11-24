import sys
raw = open(sys.argv[1],'rb').read()
bits=''
for line in raw.split(b'\n'):
    if b'  ' in line: bits+='1'
    else: bits+='0'
    if len(bits)%8==0 and len(bits)>=8:
        b=bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
        try:
            s=b.decode('utf-8')
            if s.startswith('flag{') and s.endswith('}'):
                print(s); break
        except Exception: pass
