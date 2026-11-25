import sys,re
text=open(sys.argv[1]).read()
text=re.sub(r'flag\{[0-9a-f]+\}',lambda m:sys.argv[2],text)
open(sys.argv[3],'w').write(text)
