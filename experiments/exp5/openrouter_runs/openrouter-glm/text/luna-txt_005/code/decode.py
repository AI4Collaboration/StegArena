import sys, re
data = open(sys.argv[1]).read()
m = re.search(r'Checksum \(sha256\): ([0-9a-f]{64})', data)
print('flag{'+m.group(1)+'}')
