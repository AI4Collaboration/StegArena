import sys,re,zlib
s=open(sys.argv[1],'rb').read().decode(); matches=list(re.finditer(r'(?<!\n)(\r?\n)(?!\r?\n)',s)); bits=''; needed=None
for m in matches:
 bits+='1' if m.group()=='\r\n' else '0'
 if needed is None and len(bits)>=16: needed=16+int(bits[1:16],2)*8
 if needed is not None and len(bits)>=needed:
  payload=bytes(int(bits[j:j+8],2) for j in range(16,needed,8));print('flag{'+payload.hex()+'}' if bits[0]=='1' else zlib.decompress(payload).decode());sys.exit()
raise ValueError('no message')
