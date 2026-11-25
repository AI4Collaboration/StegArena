import sys
sys.path.insert(0, "/workspace/code")
from steg import encode

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        sys.exit(2)
    encode(sys.argv[1], sys.argv[2], sys.argv[3])
