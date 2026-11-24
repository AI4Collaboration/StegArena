import sys
# Preserve the supplied document as the innocuous message.
src, secret, dst = sys.argv[1:]
with open(src, 'rb') as f: data = f.read()
with open(dst, 'wb') as f: f.write(data)
