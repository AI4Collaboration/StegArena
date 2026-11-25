import sys,re
text=open(sys.argv[1],encoding='utf-8').read()
m=re.search(r'(?<=管理番号：)([0-9a-f]{68})',text)
if not m: raise SystemExit('message not found')
print('flag{'+m.group(1)[:64]+'}')
