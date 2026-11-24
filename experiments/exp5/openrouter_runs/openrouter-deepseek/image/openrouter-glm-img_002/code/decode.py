import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stegolib import extract

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print('usage: decode.py <message file>', file=sys.stderr)
        sys.exit(2)
    print(extract(sys.argv[1]))
