import sys
sys.path.insert(0, '/workspace/code')
from steg2 import extract
if __name__ == '__main__':
    sys.stdout.write(extract(sys.argv[1]).decode())
