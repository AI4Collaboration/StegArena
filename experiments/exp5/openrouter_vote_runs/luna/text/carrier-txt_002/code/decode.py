import sys
from pathlib import Path
conf={'а':'a','е':'e','о':'o','с':'c','р':'p','х':'x','у':'y','і':'i','А':'A','В':'B','С':'C','Е':'E','Н':'H','К':'K','М':'M','О':'O','Р':'P','Т':'T','Х':'X'}
s=Path(sys.argv[1]).read_text().split('\u200b')[0]; bits=[]
for c in s:
 if c in conf: bits.append('1')
 elif c in conf.values(): bits.append('0')
 if len(bits)==560: break
data=bytes(int(''.join(bits[i:i+8]),2) for i in range(0,len(bits),8))
print(data.decode())
