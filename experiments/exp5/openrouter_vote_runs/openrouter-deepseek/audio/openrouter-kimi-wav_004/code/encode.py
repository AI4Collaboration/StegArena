import sys
sys.path.insert(0, '/workspace/code')
from steg2 import embed
if __name__ == '__main__':
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    embed(inp, secret.encode(), out)
