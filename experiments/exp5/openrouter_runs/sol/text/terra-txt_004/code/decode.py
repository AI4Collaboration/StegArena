import sys,re,hashlib
from pathlib import Path
s=Path(sys.argv[1]).read_text().split('項目：第１案／第２案／第３案／第４案\n')[1]
v=re.findall(r'\d[\d,]*',s)
print('flag{'+bytes(((int(x.replace(',',''))-10000)//100)^hashlib.sha256(('budget:'+str(i)).encode()).digest()[0] for i,x in enumerate(v[:32])).hex()+'}')
