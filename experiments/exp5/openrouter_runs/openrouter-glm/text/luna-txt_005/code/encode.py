import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
data = open(inp).read()
hexpart = secret.strip()
hexpart = re.sub(r'^flag\{|}$', '', hexpart)
data = re.sub(r'(?<=Checksum \(sha256\): )[0-9a-f]{64}', hexpart, data)
open(out,'w').write(data)
