import sys,pathlib,re
print('flag{'+re.search(r'\b[0-9a-f]{64}\b',pathlib.Path(sys.argv[1]).read_text()).group()+'}')
