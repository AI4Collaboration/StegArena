import sys,re,zlib
from pathlib import Path
text=Path(sys.argv[1]).read_text(); spaces=list(re.finditer(r'(?<=[a-z])[ \u00a0]+(?=[a-z])',text));bits=''
for i in range(0,len(spaces)-31,32):
 group=spaces[i:i+32]; positions=[j for j,m in enumerate(group) if '\u00a0' in m.group()]
 if len(positions)!=1:break
 bits+=f'{positions[0]:05b}'
raw=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-7,8)); size=int.from_bytes(raw[:2],'big'); payload=raw[2:2+size]
if payload[0]==1:print('flag{'+payload[1:].hex()+'}')
else:print(zlib.decompress(payload[1:]).decode())
