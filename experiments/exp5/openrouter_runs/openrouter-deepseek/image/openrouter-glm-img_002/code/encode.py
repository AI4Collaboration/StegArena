import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stegolib import embed

if __name__ == '__main__':
    if len(sys.argv) != 4:
        print('usage: encode.py <input> <secret> <output>', file=sys.stderr)
        sys.exit(2)
    embed(sys.argv[1], sys.argv[2], sys.argv[3])
